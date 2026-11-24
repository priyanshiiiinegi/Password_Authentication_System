import tkinter as tk
from tkinter import messagebox

from database import create_tables
from auth import register_user, login_user

# Make sure the database and table exist (fixes "no such table" crash)
create_tables()


# Main Window
root = tk.Tk()
root.title("Password Authentication System")
root.geometry("450x500")
root.resizable(False, False)
root.configure(bg="#1e293b")


# Heading
heading = tk.Label(
    root,
    text="Password Authentication System",
    font=("Arial", 17, "bold"),
    bg="#1e293b",
    fg="white"
)
heading.pack(pady=25)


# Username
username_label = tk.Label(
    root,
    text="Username",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white"
)
username_label.pack()

username_entry = tk.Entry(root, font=("Arial", 12), width=30)
username_entry.pack(pady=8)


# Password
password_label = tk.Label(
    root,
    text="Password",
    font=("Arial", 12),
    bg="#1e293b",
    fg="white"
)
password_label.pack(pady=5)

password_entry = tk.Entry(
    root,
    font=("Arial", 12),
    width=30,
    show="*"
)
password_entry.pack(pady=8)

# Password rule hint (applies at registration)
hint_label = tk.Label(
    root,
    text="Password: 8+ chars, uppercase, lowercase, digit and symbol",
    font=("Arial", 9),
    bg="#1e293b",
    fg="#94a3b8"
)
hint_label.pack()


# Show Password
def toggle_password():
    if password_entry.cget("show") == "*":
        password_entry.config(show="")
    else:
        password_entry.config(show="*")


show_password = tk.BooleanVar()

show_checkbox = tk.Checkbutton(
    root,
    text="Show Password",
    variable=show_password,
    command=toggle_password,
    bg="#1e293b",
    fg="white",
    selectcolor="#1e293b"
)
show_checkbox.pack(pady=5)


# Register Function
def register():
    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning(
            "Input Error",
            "Please enter username and password."
        )
        return

    success, message = register_user(username, password)

    if success:
        messagebox.showinfo("Registration", message)
    else:
        messagebox.showerror("Registration Failed", message)

    password_entry.delete(0, tk.END)


# Login Function
def login():
    username = username_entry.get().strip()
    password = password_entry.get()

    if not username or not password:
        messagebox.showwarning(
            "Input Error",
            "Please enter username and password."
        )
        return

    success, message = login_user(username, password)

    if success:
        messagebox.showinfo("Login Successful", message)
    else:
        messagebox.showerror("Login Failed", message)

    # Never leave the password sitting in the box
    password_entry.delete(0, tk.END)


# Register Button
register_button = tk.Button(
    root,
    text="Register",
    font=("Arial", 12, "bold"),
    width=20,
    bg="#2563eb",
    fg="white",
    command=register
)
register_button.pack(pady=12)


# Login Button
login_button = tk.Button(
    root,
    text="Login",
    font=("Arial", 12, "bold"),
    width=20,
    bg="#16a34a",
    fg="white",
    command=login
)
login_button.pack(pady=5)


# Press Enter to log in
root.bind("<Return>", lambda event: login())


# Run Application
root.mainloop()
