import sqlite3

conn = sqlite3.connect("service.db")
cur = conn.cursor()

cur.execute("ALTER TABLE users ADD COLUMN delivery_code TEXT")

cur.execute("PRAGMA table_info(users)")
print(cur.fetchall())
