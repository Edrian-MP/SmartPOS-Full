import tkinter as tk
import sys
import logging
import os
import socket
import subprocess
import threading
import queue
import config
from urllib.parse import urlparse
from modules.logging_setup import configure_logging
from modules.checkout_service import CheckoutService, PrintRetryWorker
from ui.styles import apply_styles
from ui.login_window import LoginWindow
from ui.seller_pos import SellerPOS
from ui.admin_dashboard import AdminDashboard
from ui.customer_display import CustomerDisplay
from modules.ai_engine import AIEngine
from modules.db_manager import DatabaseManager
from modules.cloud_sync import CloudSyncWorker
from modules.realtime_products import SupabaseProductsListener
from modules.realtime_adjustments import SupabaseAdjustmentsListener
from modules.cloud_stock import SupabaseStockWorker
from drivers.camera_driver import CameraSystem
from drivers.scale_driver import SmartScale
from drivers.printer_driver import InvoicePrinter

configure_logging()
logger = logging.getLogger(__name__)


class FallbackCameraSystem:
    def get_ui_frame(self, copy_frame=True):
        return None

    def get_raw_frame(self, index=0):
        return None

    def get_all_raw_frames(self):
        return []

    def get_camera_count(self):
        return 0

    def release(self):
        return


class FallbackScale:
    def get_weight(self):
        return 0.0

    def tare(self):
        return

    def stop(self):
        return

    def get_calibration_factor(self):
        return 1.0

    def set_calibration_factor(self, factor, persist=True):
        return False

class SmartPOSApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Smart POS System")
        self.current_user = None
        self.local_receiver_process = None
        self.active_screen = None
        self.products_listener = None
        self.adjustments_listener = None
        self.stock_worker = None
        self._product_change_queue = queue.Queue()
        self._shutdown_started = False
        self.startup_issues = []
        
        # --- UI FIX: TRUE FULLSCREEN KIOSK MODE ---
        # 1. Dynamically fetch the physical screen dimensions of the Pi
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_w}x{screen_h}+0+0")
        
        # 2. Force the application into True Fullscreen 
        # (This bypasses the Linux taskbar and removes the title bar completely)
        self.root.attributes('-fullscreen', True)
        
        # Allow pressing the 'Escape' key to exit fullscreen if you need to access the Pi desktop
        self.root.bind("<Escape>", lambda event: self.root.attributes("-fullscreen", False))
        
        # 3. Ensure it stays on top initially during the boot sequence
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(1000, lambda: self.root.attributes('-topmost', False))
        
        # Apply the theme
        apply_styles(self.root)
        self.root.configure(bg="#f4f6f9")

        # --- KIOSK: HIDE MOUSE CURSOR EVERYWHERE ---
        # Set on root window and monkey-patch Toplevel so every dialog/popup
        # created anywhere in the app automatically gets cursor="none".
        self.root.config(cursor="none")
        _orig_tl_init = tk.Toplevel.__init__
        def _tl_no_cursor(self_tl, *a, **kw):
            _orig_tl_init(self_tl, *a, **kw)
            try: self_tl.config(cursor="none")
            except Exception: pass
        tk.Toplevel.__init__ = _tl_no_cursor

        self._initialize_runtime_components()
        self.root.after(250, self._drain_product_change_queue)

        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)

        # --- LAUNCH CUSTOMER DISPLAY ---
        self.customer_display = CustomerDisplay(self.root)
        self.root.customer_display = self.customer_display

        self.show_login()

    def _initialize_runtime_components(self):
        self.db = DatabaseManager()
        db_ok, db_integrity = self.db.run_integrity_check()
        if not db_ok:
            raise RuntimeError(f"Database integrity check failed: {db_integrity}")

        self.cloud_sync = CloudSyncWorker(
            db_path=config.DB_PATH,
            endpoint=config.CLOUD_SYNC_ENDPOINT,
            api_key=config.CLOUD_SYNC_API_KEY,
            enabled=config.CLOUD_SYNC_ENABLED,
            interval_seconds=config.CLOUD_SYNC_INTERVAL_SECONDS,
            timeout_seconds=config.CLOUD_SYNC_TIMEOUT_SECONDS,
            batch_size=config.CLOUD_SYNC_BATCH_SIZE,
            max_retries=config.CLOUD_SYNC_MAX_RETRIES,
            retry_base_seconds=getattr(config, "CLOUD_SYNC_RETRY_BASE_SECONDS", 4),
            retry_max_seconds=getattr(config, "CLOUD_SYNC_RETRY_MAX_SECONDS", 300),
            retry_jitter_seconds=getattr(config, "CLOUD_SYNC_RETRY_JITTER_SECONDS", 0.75),
        )
        self.root.cloud_sync = self.cloud_sync
        self.products_listener = SupabaseProductsListener(
            self.db,
            os.getenv("SUPABASE_URL", ""),
            os.getenv("SUPABASE_SERVICE_ROLE_KEY", ""),
            on_change=self._on_product_change,
        )
        self.products_listener.start()
        self.adjustments_listener = SupabaseAdjustmentsListener(
            self.db,
            os.getenv("SUPABASE_URL", ""),
            os.getenv("SUPABASE_SERVICE_ROLE_KEY", ""),
            on_change=self._on_product_change,
        )
        self.adjustments_listener.start()
        self.stock_worker = SupabaseStockWorker(
            self.db,
            os.getenv("SUPABASE_URL", ""),
            os.getenv("SUPABASE_SERVICE_ROLE_KEY", ""),
            on_refresh=self._on_product_change,
        )
        self.stock_worker.start()
        self._maybe_start_local_cloud_receiver()
        self.cloud_sync.start()

        try:
            self.camera = CameraSystem()
        except Exception as e:
            self.camera = FallbackCameraSystem()
            self.startup_issues.append(f"Camera unavailable: {e}")
            logger.warning("Camera startup failed; using degraded fallback: %s", e)

        self.ai_engine = AIEngine()
        if hasattr(self.ai_engine, "get_runtime_status") and callable(self.ai_engine.get_runtime_status):
            try:
                ai_status = self.ai_engine.get_runtime_status()
                if not ai_status.get("feature_extractor_ready", False):
                    self.startup_issues.append(
                        f"AI model unavailable: {ai_status.get('model_error') or 'unknown error'}"
                    )
                    logger.error("AI disabled at startup: %s", ai_status.get("model_error"))
                elif int(ai_status.get("profiles_loaded", 0)) <= 0:
                    self.startup_issues.append("AI started without recognition profiles.")
                    logger.warning("AI started without recognition profiles. Train products in Admin > Training.")
            except Exception as e:
                logger.warning("Could not read AI startup status: %s", e)

        try:
            self.scale = SmartScale(port='/dev/ttyUSB0')
        except Exception as e:
            self.scale = FallbackScale()
            self.startup_issues.append(f"Scale unavailable: {e}")
            logger.warning("Scale startup failed; using degraded fallback: %s", e)

        self.printer = InvoicePrinter()
        self.checkout_service = CheckoutService(self.db, self.printer)
        self.print_retry_worker = PrintRetryWorker(
            self.checkout_service,
            interval_seconds=getattr(config, "PRINT_RETRY_WORKER_INTERVAL_SECONDS", 15),
            batch_size=getattr(config, "PRINT_RETRY_BATCH_SIZE", 10),
        )
        self.print_retry_worker.start()

        self._run_startup_recovery()
        self._log_startup_health()

    def _run_startup_recovery(self):
        try:
            printed_count, failed_count = self.checkout_service.replay_pending_print_jobs(limit=25)
            if printed_count > 0 or failed_count > 0:
                logger.info(
                    "Startup print queue replay completed printed=%s failed=%s",
                    printed_count,
                    failed_count,
                )
        except Exception as e:
            logger.warning("Startup print queue replay failed: %s", e)

        def _sync_replay_worker():
            try:
                ok, message = self.cloud_sync.sync_now()
                if ok:
                    logger.info("Startup cloud sync replay: %s", message)
                else:
                    logger.warning("Startup cloud sync replay failed: %s", message)
            except Exception as replay_error:
                logger.warning("Startup cloud sync replay error: %s", replay_error)

        if getattr(self.cloud_sync, "enabled", False) and bool(getattr(self.cloud_sync, "endpoint", "")):
            threading.Thread(target=_sync_replay_worker, daemon=True).start()

    def _log_startup_health(self):
        if not self.startup_issues:
            logger.info("Startup health checks passed.")
            return

        for issue in self.startup_issues:
            logger.warning("Startup degraded mode: %s", issue)

    def _is_port_open(self, host, port):
        try:
            with socket.create_connection((host, int(port)), timeout=1.0):
                return True
        except OSError:
            return False

    def _should_auto_start_local_receiver(self):
        if not config.CLOUD_SYNC_ENABLED:
            return False
        if not bool(getattr(config, "CLOUD_AUTO_START_LOCAL_RECEIVER", True)):
            return False

        endpoint = str(config.CLOUD_SYNC_ENDPOINT or "").strip()
        if not endpoint:
            return False

        parsed = urlparse(endpoint)
        host = (parsed.hostname or "").strip().lower()
        return host in {"127.0.0.1", "localhost"}

    def _maybe_start_local_cloud_receiver(self):
        if not self._should_auto_start_local_receiver():
            return

        host = str(getattr(config, "CLOUD_LOCAL_RECEIVER_HOST", "127.0.0.1") or "127.0.0.1")
        port = int(getattr(config, "CLOUD_LOCAL_RECEIVER_PORT", 8080) or 8080)
        if self._is_port_open(host, port):
            logger.info("Cloud receiver already running at %s:%s", host, port)
            return

        command = [
            sys.executable,
            "-m",
            "uvicorn",
            "cloud_sync_server.app:app",
            "--host",
            host,
            "--port",
            str(port),
        ]
        try:
            self.local_receiver_process = subprocess.Popen(
                command,
                cwd=config.BASE_DIR,
                env=dict(os.environ),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            logger.info("Started local cloud receiver on %s:%s", host, port)
        except Exception as e:
            self.local_receiver_process = None
            logger.warning("Could not auto-start local cloud receiver: %s", e)

    def show_login(self):
        self.clear_frame()
        self.current_user = None
        if hasattr(self, 'customer_display'):
            self.customer_display.show_idle()
        LoginWindow(self.root, self.db, self.on_login_success, self.shutdown)

    def on_login_success(self, user_info):
        self.clear_frame()
        self.current_user = user_info or {}
        role = self.current_user.get("role")
        if role == "Owner":
            self.customer_display.show_idle()
            self.active_screen = AdminDashboard(
                self.root,
                self.db,
                self.camera,
                self.show_login,
                ai_engine=self.ai_engine,
                scale=self.scale
            )
        else:
            self.customer_display.show_selling()
            self.active_screen = SellerPOS(
                self.root,
                self.db,
                self.camera,
                self.scale,
                self.printer,
                self.show_login,
                current_user=self.current_user,
                ai_engine=self.ai_engine,
                checkout_service=self.checkout_service,
            )

    def _on_product_change(self, _record=None):
        self._product_change_queue.put(True)

    def _drain_product_change_queue(self):
        if self._shutdown_started:
            return

        has_changes = False
        try:
            while True:
                self._product_change_queue.get_nowait()
                has_changes = True
        except queue.Empty:
            pass

        if has_changes:
            screen = self.active_screen
            if screen is not None:
                refresh_inventory = getattr(screen, "refresh_inventory", None)
                refresh_products = getattr(screen, "refresh_products", None)
                if callable(refresh_inventory):
                    refresh_inventory()
                elif callable(refresh_products):
                    refresh_products()

        try:
            self.root.after(250, self._drain_product_change_queue)
        except tk.TclError:
            return

    def clear_frame(self):
        for widget in self.root.winfo_children():
            if not isinstance(widget, tk.Toplevel):
                widget.destroy()

    def _shutdown_runtime_components(self):
        if self._shutdown_started:
            return
        self._shutdown_started = True

        try:
            if hasattr(self, 'print_retry_worker') and self.print_retry_worker is not None:
                self.print_retry_worker.stop()
        except Exception as e:
            logger.warning("Print retry worker stop failed: %s", e)

        try:
            if hasattr(self, 'products_listener') and self.products_listener is not None:
                self.products_listener.stop()
            if hasattr(self, 'adjustments_listener') and self.adjustments_listener is not None:
                self.adjustments_listener.stop()
            if hasattr(self, 'stock_worker') and self.stock_worker is not None:
                self.stock_worker.stop()
        except Exception as e:
            logger.warning("Supabase worker stop failed: %s", e)

        try:
            if hasattr(self, 'cloud_sync') and self.cloud_sync is not None:
                self.cloud_sync.stop()
        except Exception as e:
            logger.warning("Cloud sync stop failed: %s", e)

        try:
            if hasattr(self, 'camera') and self.camera is not None and hasattr(self.camera, 'release'):
                self.camera.release()
        except Exception as e:
            logger.warning("Camera release failed: %s", e)

        try:
            if hasattr(self, 'scale') and self.scale is not None and hasattr(self.scale, 'stop'):
                self.scale.stop()
        except Exception as e:
            logger.warning("Scale stop failed: %s", e)

        try:
            if self.local_receiver_process is not None and self.local_receiver_process.poll() is None:
                self.local_receiver_process.terminate()
                try:
                    self.local_receiver_process.wait(timeout=2.0)
                except Exception:
                    self.local_receiver_process.kill()
        except Exception as e:
            logger.warning("Local receiver stop failed: %s", e)

        try:
            if hasattr(self, 'db') and self.db is not None:
                self.db.close()
        except Exception as e:
            logger.warning("Database close failed: %s", e)

    def shutdown(self):
        self._shutdown_runtime_components()

        try:
            self.root.destroy()
        finally:
            sys.exit()

    def run(self):
        try:
            self.root.mainloop()
        finally:
            self._shutdown_runtime_components()

if __name__ == "__main__":
    app = SmartPOSApp()
    app.run()
