import tkinter as tk
from tkinter import ttk
import config

class PopupBase(tk.Toplevel):
    def __init__(self, parent, title="", color="#bdc3c7", width=None, height=None, **kwargs):
        super().__init__(parent, **kwargs)
        self.configure(bg="white", highlightbackground=color, highlightthickness=2)
        self.transient(parent)
        self.overrideredirect(True)
        self.withdraw()
        
        self.parent = parent
        self.popup_width = width
        self.popup_height = height
        
        if title:
            self.add_header(title)
        
    def add_header(self, title):
        self.top_bar = tk.Frame(self, bg="white")
        self.top_bar.pack(fill=tk.X, padx=10, pady=(10, 0))
        ttk.Label(self.top_bar, text=title, font=("Segoe UI", 12, "bold"), background="white").pack(side=tk.LEFT)
        close_btn = tk.Button(self.top_bar, text="✖", font=("Segoe UI", 12), bg="#e74c3c", fg="white", relief="flat", command=self.close, width=3)
        close_btn.pack(side=tk.RIGHT)
        
    def create_action_button(self, parent, text, style="Primary.TButton", command=None, **pack_kwargs):
        btn = ttk.Button(parent, text=text, style=style, command=command)
        if not pack_kwargs:
            pack_kwargs = {"side": tk.LEFT, "padx": 5, "pady": 0}
        btn.pack(**pack_kwargs)
        return btn
        
    def center_and_show(self):
        self.update_idletasks()
        
        dw = self.popup_width if self.popup_width else self.winfo_reqwidth()
        dh = self.popup_height if self.popup_height else self.winfo_reqheight()
        
        sw = config.SCREEN_MAIN_W
        sh = config.SCREEN_MAIN_H
        dx = (sw - dw) // 2
        dy = (sh - dh) // 2
        self.geometry(f"{dw}x{dh}+{dx}+{dy}")
        
        self.deiconify()
        self.grab_set()
        
    def close(self):
        try:
            if self.winfo_exists() and self.grab_current() == self:
                self.grab_release()
        except Exception:
            pass
        try:
            if self.winfo_exists():
                self.destroy()
        except Exception:
            pass
