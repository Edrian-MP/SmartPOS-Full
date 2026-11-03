import datetime
import math
import tkinter as tk
from tkinter import ttk
import config

class LoginWindow:
    def _failed_attempt_message(self, failed_count):
        if failed_count == 1:
            return "Incorrect PIN. Attempts remaining: 2"
        if failed_count == 2:
            return "Incorrect PIN. Attempts remaining: 1"
        if failed_count == config.PIN_LOCKOUT_THRESHOLD:
            return f"Too many failed attempts. Account locked for {int(config.PIN_LOCKOUT_SECONDS)} seconds."
        if failed_count == config.PIN_ADMIN_LOCK_THRESHOLD - 1:
            return (
                "Incorrect PIN. Warning: One more failed attempt may require administrator verification. "
                "Attempts remaining: 1"
            )
        if failed_count >= config.PIN_ADMIN_LOCK_THRESHOLD:
            return (
                "Too many failed attempts. This account has been temporarily disabled. "
                "Please contact the administrator."
            )
        return "Incorrect PIN."

    def _lockout_active_message(self, lock_until):
        now = datetime.datetime.now(datetime.timezone.utc)
        remaining_seconds = max(0, int(math.ceil((lock_until - now).total_seconds())))
        minutes, seconds = divmod(remaining_seconds, 60)
        return f"Account locked. Try again in {minutes:02d}:{seconds:02d}"

    def __init__(self, root, db, on_login_success, shutdown_callback=None):
        self.root = root
        self.db = db
        self.on_login_success = on_login_success
        self.shutdown_callback = shutdown_callback
        self.global_lock_key = "GLOBAL"
        
        # Ensure background matches theme
        self.root.configure(bg="#f4f6f9")
        
        self.setup_ui()

    def setup_ui(self):
        # --- MAIN LAYOUT ---
        # Using place(relx=0.5, rely=0.5) ensures PERFECT CENTERING
        # relative to the 1280x800 window.
        main_frame = ttk.Frame(self.root, style="Main.TFrame")
        main_frame.pack(fill="both", expand=True)
        
        # --- SHUTDOWN BUTTON (Top Right) ---
        # Parented to main_frame so it renders on top of the background
        if self.shutdown_callback:
            btn_exit = tk.Button(main_frame, text="⏻", font=("Segoe UI", 16, "bold"), 
                                 bg="#c0392b", fg="white", bd=0, 
                                 command=self.shutdown_callback)
            
            # Use relative placement (relx=1.0) anchored to the North-East (ne)
            btn_exit.place(relx=1.0, rely=0.0, x=-20, y=20, anchor="ne", width=50, height=50)
        
        # Card Content
        content = ttk.Frame(main_frame, style="Card.TFrame", padding=50)
        content.place(relx=0.5, rely=0.5, anchor="center")

        # Header
        ttk.Label(content, text="SMART POS", style="Brand.TLabel", 
                  background="white", foreground=config.THEME_COLOR).pack(pady=(0, 15))
        
        ttk.Label(content, text="Enter Access PIN", style="Card.TLabel", 
                  foreground="#7f8c8d").pack(pady=(0, 25))

        # PIN Entry
        self.pin_var = tk.StringVar()
        self.entry = ttk.Entry(content, textvariable=self.pin_var, show="•", 
                              font=("Arial", 36), justify="center", width=8, style="TEntry")
        self.entry.pack(pady=(0, 30), ipady=15)
        self.entry.focus()

        # Numpad Container
        btn_frame = tk.Frame(content, bg="white")
        btn_frame.pack()

        keys = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'C', '0', 'GO']
        r, c = 0, 0
        
        for key in keys:
            # Button Logic
            if key == 'GO':
                bg_color = config.ACCENT_COLOR
                fg_color = "white"
                cmd = self.login
                relief = "flat"
            elif key == 'C':
                bg_color = config.WARNING_COLOR
                fg_color = "white"
                cmd = self.clear
                relief = "flat"
            else:
                bg_color = "#ecf0f1"
                fg_color = "#2c3e50"
                cmd = lambda k=key: self.press(k)
                relief = "flat"

            btn = tk.Button(btn_frame, text=key, font=("Segoe UI", 18, "bold"), 
                            width=6, height=2, bg=bg_color, fg=fg_color, 
                            relief=relief, activebackground="#bdc3c7",
                            command=cmd, borderwidth=0)
            
            btn.grid(row=r, column=c, padx=10, pady=10)
            c += 1
            if c > 2:
                c = 0
                r += 1

        footer = tk.Frame(content, bg="white")
        footer.pack(fill=tk.X, pady=(18, 0))
        tk.Frame(footer, bg=config.ACCENT_COLOR, height=1, width=56).pack()
        tk.Label(
            footer,
            text="© 2026 SmartPOS by Monforge",
            font=("Segoe UI", 9),
            bg="white",
            fg="#7f8c8d",
        ).pack(pady=(8, 0))

    def press(self, key):
        if len(self.pin_var.get()) < 4:
            self.entry.insert(tk.END, key)

    def clear(self):
        self.entry.delete(0, tk.END)

    def show_login_message(self, title, message, button_label="TRY AGAIN"):
        popup = tk.Toplevel(self.root)
        popup.overrideredirect(True)
        popup.transient(self.root)
        popup.attributes("-topmost", True)

        self.root.update_idletasks()
        popup_w, popup_h = 420, 230
        x = self.root.winfo_x() + (self.root.winfo_width() - popup_w) // 2
        y = self.root.winfo_y() + (self.root.winfo_height() - popup_h) // 2
        popup.geometry(f"{popup_w}x{popup_h}+{x}+{y}")
        popup.configure(bg=config.THEME_COLOR)

        card = tk.Frame(popup, bg="white")
        card.pack(fill=tk.BOTH, expand=True, padx=3, pady=3)

        header = tk.Frame(card, bg=config.DANGER_COLOR, pady=16)
        header.pack(fill=tk.X)
        tk.Label(header, text=title, font=("Segoe UI", 16, "bold"),
             bg=config.DANGER_COLOR, fg="white").pack()

        body = tk.Frame(card, bg="white")
        body.pack(fill=tk.BOTH, expand=True)

        tk.Label(
            body,
            text=message,
            font=("Segoe UI", 12, "bold"),
            bg="white",
            fg=config.THEME_COLOR,
            wraplength=360,
            justify="center",
        ).pack(pady=(24, 8))

        def close_popup(event=None):
            popup.destroy()

        tk.Button(body, text=button_label, font=("Segoe UI", 12, "bold"),
                  bg=config.DANGER_COLOR, fg="white", relief="flat",
                  activebackground="#e74c3c", activeforeground="white",
                  padx=22, pady=8, command=close_popup).pack(pady=(20, 0))

        popup.bind("<Return>", close_popup)
        popup.bind("<Escape>", close_popup)

        popup.grab_set()
        popup.focus_force()
        self.root.wait_window(popup)

    def show_invalid_pin_popup(self):
        self.show_login_message("INVALID PIN", "The PIN you entered is incorrect.")

    def login(self):
        pin = self.pin_var.get()
        pin_key = str(pin).strip() or "EMPTY"

        global_lock = self.db.get_pin_lockout_state(self.global_lock_key)
        if global_lock["admin_locked"]:
            if self.db.verify_admin_pin(pin):
                self.db.reset_all_pin_lockouts()
                user_info = self.db.get_user_by_pin(pin)
                if user_info:
                    self.on_login_success(user_info)
                    return
            self.show_login_message(
                "ACCOUNT DISABLED",
                self._failed_attempt_message(config.PIN_ADMIN_LOCK_THRESHOLD),
            )
            self.clear()
            self.entry.focus_set()
            return

        lock_state = self.db.get_pin_lockout_state(pin_key)
        if lock_state["admin_locked"]:
            self.db.set_pin_admin_lock(self.global_lock_key)
            self.show_login_message(
                "ACCOUNT DISABLED",
                self._failed_attempt_message(config.PIN_ADMIN_LOCK_THRESHOLD),
            )
            self.clear()
            self.entry.focus_set()
            return

        lock_until = lock_state["lock_until"]
        if lock_until:
            self.show_login_message("ACCOUNT LOCKED", self._lockout_active_message(lock_until))
            self.clear()
            self.entry.focus_set()
            return

        user_info = self.db.get_user_by_pin(pin)
        if user_info:
            self.db.reset_pin_lockout(pin_key)
            self.on_login_success(user_info)
            return

        lock_state = self.db.record_failed_pin_attempt(
            pin_key,
            config.PIN_LOCKOUT_THRESHOLD,
            config.PIN_ADMIN_LOCK_THRESHOLD,
            config.PIN_LOCKOUT_SECONDS,
        )
        failed_count = lock_state["failed_count"]
        message = self._failed_attempt_message(failed_count)

        if lock_state["admin_locked"]:
            self.db.set_pin_admin_lock(self.global_lock_key)
            self.show_login_message("ACCOUNT DISABLED", message)
            self.clear()
            self.entry.focus_set()
            return

        if failed_count == config.PIN_LOCKOUT_THRESHOLD:
            title = "ACCOUNT LOCKED"
        else:
            title = "INVALID PIN"

        self.show_login_message(title, message)
        self.clear()
        self.entry.focus_set()
