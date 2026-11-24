from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT username, failed_attempts, is_locked
    FROM users
""")

users = cursor.fetchall()

print("===== ACCOUNT STATUS =====")
for username, failed_attempts, is_locked in users:
    print(f"{username}: {failed_attempts} failed attempt(s), locked={bool(is_locked)}")

connection.close()
