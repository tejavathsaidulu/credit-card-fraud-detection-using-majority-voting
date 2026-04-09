import sqlite3

conn = sqlite3.connect("fraud_app.db")
c = conn.cursor()

# Drop old tables if exist (important)
c.execute("DROP TABLE IF EXISTS users")
c.execute("DROP TABLE IF EXISTS history")

# Create fresh tables
c.execute("""
CREATE TABLE users(
    username TEXT PRIMARY KEY,
    password TEXT
)
""")

c.execute("""
CREATE TABLE history(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    result TEXT,
    timestamp TEXT
)
""")

conn.commit()
conn.close()

print("✅ Database reset and created successfully!")