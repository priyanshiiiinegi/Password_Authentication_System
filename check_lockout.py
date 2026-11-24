
from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT username, failed_attempts, is_locked
    FROM users
""")

users = cursor.fetchall()

print("===== ACCOUNT STATUS =====")

for user in users:
    print("\nUsername:", user[0])
    print("Failed Attempts:", user[1])
    print("Account Locked:", bool(user[2]))

connection.close()
