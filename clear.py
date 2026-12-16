import sqlite3

conn = sqlite3.connect("gateway.db")
cursor = conn.cursor()

cursor.execute("DELETE FROM logs")

conn.commit()
conn.close()

print("All logs deleted successfully!")