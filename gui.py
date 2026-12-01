"""Simple graphical interface for the password authentication demo."""

import math
import time
import tkinter as tk
from tkinter import messagebox

from auth import login_user, normalize_username, register_user
from database import create_tables
from lockout import get_lock_remaining


BACKGROUND = "#F3ECFF"
PANEL = "#DCCBFF"
CREAM = "#FFFFFF"
TEXT = "#3B2852"
MUTED = "#6B4C8D"
ACCENT = "#70519B"
SUCCESS = "#6B4C8D"
ERROR = "#6B4C8D"
FIELD_TEXT = "#2E1D3F"
BUTTON_TEXT = "#FFFFFF"
DISABLED_BG = "#E8E1F2"
DISABLED_FG = "#9A89B0"


class AuthenticationApp:
    """Small Tkinter app for registering, logging in, and logging out."""

    def __init__(self, root):
        self.root = root
        self.root.title("Password Authentication System")
        self.root.geometry("460x500")
        self.root.resizable(False, False)
        self.root.configure(bg=BACKGROUND)

        self.username_entry = None
        self.password_entry = None
        self.login_button = None
        self.status_label = None
        self.timer_id = None
        self.lockout_username = None
        self.lockout_end = None
        self.lockouts = {}
        self.show_login_screen()

    def clear_window(self):
        """Remove the current screen before displaying the next one."""
        for widget in self.root.winfo_children():
            widget.destroy()

    def _cancel_timer(self):
        """Cancel any scheduled countdown callback."""
        if self.timer_id is not None:
            self.root.after_cancel(self.timer_id)
            self.timer_id = None

    def _set_login_enabled(self, enabled):
        """Enable or disable the login button with a clear visual state."""
        if self.login_button is None:
            return
        if enabled:
            self.login_button.config(state=tk.NORMAL, bg=PANEL, fg=TEXT)
        else:
            self.login_button.config(
                state=tk.DISABLED,
                bg=DISABLED_BG,
                disabledforeground=DISABLED_FG,
            )

    def show_login_screen(self):
        """Display the registration and login form."""
        self._cancel_timer()
        self.lockout_username = None
        self.lockout_end = None
        self.clear_window()

        tk.Label(
            self.root,
            text="Password Authentication System",
            font=("Arial", 18, "bold"),
            bg=BACKGROUND,
            fg=TEXT,
        ).pack(pady=(30, 10))

        tk.Label(
            self.root,
            text="Register an account or log in below",
            font=("Arial", 11),
            bg=BACKGROUND,
            fg=MUTED,
        ).pack(pady=(0, 20))

        form = tk.Frame(self.root, bg=BACKGROUND)
        form.pack()

        tk.Label(
            form, text="Username", font=("Arial", 11), bg=BACKGROUND, fg=TEXT
        ).grid(row=0, column=0, sticky="w", pady=6)
        self.username_entry = tk.Entry(
            form, font=("Arial", 11), width=28, bg=CREAM, fg=FIELD_TEXT
        )
        self.username_entry.grid(row=1, column=0, pady=(0, 10))
        self.username_entry.bind("<KeyRelease>", self._on_username_change)

        tk.Label(
            form, text="Password", font=("Arial", 11), bg=BACKGROUND, fg=TEXT
        ).grid(row=2, column=0, sticky="w", pady=6)
        password_row = tk.Frame(form, bg=BACKGROUND)
        password_row.grid(row=3, column=0, pady=(0, 4))
        self.password_entry = tk.Entry(
            password_row, font=("Arial", 11), width=20, show="*", bg=CREAM, fg=FIELD_TEXT
        )
        self.password_entry.grid(row=0, column=0, padx=(0, 6))
        self.show_password = tk.BooleanVar(value=False)
        tk.Checkbutton(
            password_row,
            text="Show",
            variable=self.show_password,
            command=self.toggle_password,
            bg=BACKGROUND,
            fg=TEXT,
            activebackground=BACKGROUND,
            activeforeground=TEXT,
            selectcolor=PANEL,
        ).grid(row=0, column=1)

        tk.Label(
            form,
            text="8+ characters with uppercase, lowercase, digit and symbol",
            font=("Arial", 9),
            bg=BACKGROUND,
            fg=MUTED,
        ).grid(row=4, column=0, pady=(0, 18))

        buttons = tk.Frame(self.root, bg=BACKGROUND)
        buttons.pack()

        tk.Button(
            buttons,
            text="Register",
            width=14,
            font=("Arial", 11, "bold"),
            bg=ACCENT,
            fg=BUTTON_TEXT,
            activebackground=PANEL,
            command=self.register,
        ).grid(row=0, column=0, padx=5)
        self.login_button = tk.Button(
            buttons,
            text="Login",
            width=14,
            font=("Arial", 11, "bold"),
            bg=PANEL,
            fg=TEXT,
            activebackground=ACCENT,
            command=self.login,
        )
        self.login_button.grid(row=0, column=1, padx=5)

        self.status_label = tk.Label(
            self.root,
            text="",
            font=("Arial", 10, "bold"),
            bg=BACKGROUND,
            fg=ERROR,
            wraplength=390,
        )
        self.status_label.pack(pady=(20, 0))

        self.root.bind("<Return>", lambda event: self.login())
        self.username_entry.focus_set()

    def toggle_password(self):
        """Show or hide the password currently being entered."""
        self.password_entry.config(show="" if self.show_password.get() else "*")

    def _on_username_change(self, _event=None):
        """Sync the lockout timer and Login button when the username changes."""
        current = normalize_username(self.username_entry.get())
        if current == self.lockout_username:
            return

        active_end = self.lockouts.get(current)
        if active_end is not None:
            remaining = math.ceil(active_end - time.monotonic())
            if remaining > 0:
                self.start_lock_timer(current, remaining)
                return
            self.lockouts.pop(current, None)

        if self.lockout_username is not None:
            self._cancel_timer()
            self.lockout_username = None
            self.lockout_end = None
            self._set_login_enabled(True)
            self.status_label.config(text="")

    def update_lock_timer(self, username):
        """Update the on-screen countdown once per second while an account is locked."""
        self._cancel_timer()
        if self.lockout_end is None or username != self.lockout_username:
            return

        seconds_left = self.lockout_end - time.monotonic()
        remaining = math.ceil(seconds_left) if seconds_left > 0 else 0
        if remaining <= 0:
            db_remaining = get_lock_remaining(username)
            if db_remaining > 0:
                self.lockout_end = time.monotonic() + db_remaining
                self.lockouts[username] = self.lockout_end
                seconds_left = self.lockout_end - time.monotonic()
                remaining = math.ceil(seconds_left)
            else:
                self.lockouts.pop(username, None)
                self.lockout_username = None
                self.lockout_end = None
                self._set_login_enabled(True)
                self.status_label.config(text="You can try logging in again.", fg=SUCCESS)
                return

        minutes, seconds = divmod(remaining, 60)
        self.status_label.config(
            text=f"Account locked. Try again in {minutes:02d}:{seconds:02d}.",
            fg=ERROR,
        )
        delay_ms = max(20, int((seconds_left - (remaining - 1)) * 1000) + 15)
        self.timer_id = self.root.after(delay_ms, self.update_lock_timer, username)

    def start_lock_timer(self, username, seconds):
        """Disable login and start a reliable one-second UI countdown."""
        username = normalize_username(username)
        self._cancel_timer()

        self.lockout_username = username
        self.lockout_end = time.monotonic() + seconds
        self.lockouts[username] = self.lockout_end
        self._set_login_enabled(False)
        self.update_lock_timer(username)

    def get_credentials(self):
        """Return the entered username and password."""
        return self.username_entry.get().strip(), self.password_entry.get()

    def register(self):
        username, password = self.get_credentials()
        if not username or not password:
            messagebox.showwarning("Input error", "Please enter a username and password.")
            return

        success, message = register_user(username, password)
        if success:
            messagebox.showinfo("Registration", message)
            self.password_entry.delete(0, tk.END)
            self.status_label.config(text="Registration successful. You can now log in.", fg=SUCCESS)
        else:
            self.status_label.config(text=message, fg=ERROR)

    def login(self):
        raw_username, password = self.get_credentials()
        username = normalize_username(raw_username)

        if self.lockout_end is not None and username == self.lockout_username:
            return

        if not raw_username or not password:
            messagebox.showwarning("Input error", "Please enter a username and password.")
            return

        success, message = login_user(username, password)
        self.password_entry.delete(0, tk.END)

        if success:
            self.lockouts.pop(username, None)
            self.show_success_screen(raw_username)
        else:
            remaining = get_lock_remaining(username)
            if remaining > 0:
                self.start_lock_timer(username, remaining)
            else:
                self.status_label.config(text=message, fg=ERROR)

    def show_success_screen(self, username):
        """Show a clear confirmation after a successful login."""
        self._cancel_timer()
        self.lockout_username = None
        self.lockout_end = None
        self.clear_window()
        self.root.unbind("<Return>")

        tk.Label(
            self.root,
            text="Login Successful",
            font=("Arial", 22, "bold"),
            bg=BACKGROUND,
            fg=SUCCESS,
        ).pack(pady=(80, 18))
        tk.Label(
            self.root,
            text=f"Welcome, {username}!",
            font=("Arial", 15),
            bg=BACKGROUND,
            fg=TEXT,
        ).pack(pady=8)
        tk.Label(
            self.root,
            text="You have successfully logged in.",
            font=("Arial", 11),
            bg=BACKGROUND,
            fg=MUTED,
        ).pack(pady=8)
        tk.Button(
            self.root,
            text="Log out",
            width=18,
            font=("Arial", 11, "bold"),
            bg=ACCENT,
            fg=BUTTON_TEXT,
            activebackground=PANEL,
            command=self.show_login_screen,
        ).pack(pady=30)


if __name__ == "__main__":
    create_tables()
    root = tk.Tk()
    AuthenticationApp(root)
    root.mainloop()
