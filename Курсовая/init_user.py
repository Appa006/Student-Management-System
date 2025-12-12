from database import get_db

conn = get_db()

conn.execute("""
CREATE TABLE IF NOT EXISTS Users (
    UserID INTEGER PRIMARY KEY AUTOINCREMENT,
    Username TEXT NOT NULL UNIQUE,
    Password TEXT NOT NULL,
    Role TEXT NOT NULL CHECK(Role IN ('admin', 'user'))
)
""")

conn.execute("INSERT INTO Users (Username, Password, Role) VALUES ('admin', 'admin', 'admin')")
conn.execute("INSERT INTO Users (Username, Password, Role) VALUES ('user', 'user', 'user')")

conn.commit()
conn.close()

print("Users table created!")
