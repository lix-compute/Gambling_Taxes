import sqlite3

connection = sqlite3.connect("gambling.db")

connection.execute("DELETE FROM trades")
connection.execute("DELETE FROM imports")
connection.commit()