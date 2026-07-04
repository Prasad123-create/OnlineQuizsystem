import sqlite3

conn = sqlite3.connect('users.db')
cursor = conn.cursor()

cursor.execute("DELETE FROM users")
cursor.execute("DELETE FROM scores")

conn.commit()
conn.close()

print("All users and scores deleted successfully!")