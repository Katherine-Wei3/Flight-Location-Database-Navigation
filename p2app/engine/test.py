import sqlite3
path = "/Users/weiyining/Desktop/airport.db"
conn = sqlite3.connect(path)
print("Connected OK!")
conn.execute("PRAGMA foreign_keys = ON;")
print(conn.execute("SELECT name FROM sqlite_master WHERE type='table';").fetchall())
conn.close()