import sqlite3

conn = sqlite3.connect("gateway.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM logs")
rows = cursor.fetchall()

print(rows)

conn.close()