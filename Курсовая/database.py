import sqlite3

def get_db():
    conn = sqlite3.connect("StudentContingent.db")
    conn.row_factory = sqlite3.Row  # позволяет обращаться к колонкам по имени
    return conn
