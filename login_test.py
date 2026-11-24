
from auth import login_user

print("===== USER LOGIN SYSTEM =====")

username = input("Enter username: ")
password = input("Enter password: ")

success, message = login_user(username, password)

print("\nResult:", message)

if success:
    print("Welcome to the application!")
