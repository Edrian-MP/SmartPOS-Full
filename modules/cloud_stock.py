import asyncio
import logging
import threading

from supabase import create_async_client


logger = logging.getLogger(__name__)


class SupabaseStockWorker:
    def __init__(self, db, url, service_role_key, on_refresh=None, interval_seconds=10):
        self.db = db
        self.url = str(url or "").strip()
        self.service_role_key = str(service_role_key or "").strip()
        self.on_refresh = on_refresh
        self.interval_seconds = max(5, int(interval_seconds))
        self._stop_event = threading.Event()
        self._thread = None

    def start(self):
        if not self.url or not self.service_role_key:
            logger.warning("Supabase stock worker disabled: missing Supabase configuration.")
            return
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(
            target=self._run,
            name="supabase-stock-worker",
            daemon=True,
        )
        self._thread.start()

    def stop(self):
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)
        self._thread = None

    def _run(self):
        try:
            asyncio.run(self._poll_loop())
        except Exception as worker_error:
            if not self._stop_event.is_set():
                logger.error("Supabase stock worker stopped: %s", worker_error)

    async def _poll_loop(self):
        client = await create_async_client(self.url, self.service_role_key)
        while not self._stop_event.is_set():
            try:
                changed = await self._refresh(client)
                if changed and self.on_refresh:
                    try:
                        self.on_refresh()
                    except TypeError:
                        self.on_refresh(None)
            except Exception as refresh_error:
                logger.warning("Supabase computed stock refresh failed: %s", refresh_error)

            await asyncio.sleep(self.interval_seconds)

    async def _refresh(self, client):
        changed = False
        for product_name in self.db.get_product_names():
            response = await client.rpc("get_stock", {"p_name": product_name}).execute()
            stock = response.data
            if stock is None:
                logger.warning("Supabase returned null computed stock for %s", product_name)
                continue
            changed = self.db.set_cloud_stock(product_name, stock) or changed
        if changed:
            logger.info("Updated local computed stock cache from Supabase.")
        return changed
