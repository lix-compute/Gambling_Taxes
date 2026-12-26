import sqlite3

connection = sqlite3.connect("gambling.db")

total = connection.execute(
    "SELECT COUNT(*) FROM trades"
).fetchone()[0]

print(f"Total trades: {total}")

connection.close()