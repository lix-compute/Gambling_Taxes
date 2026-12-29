import uuid
import sqlite3
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

password_hasher = PasswordHasher()



def create_user(username, password):
    connection = sqlite3.connect("gambling.db")
    password_hash = password_hasher.hash(password)

    cursor = connection.execute(
        "INSERT INTO users (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )

    connection.commit()
    return cursor.lastrowid
    try:
        connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL UNIQUE,
        password_hash TEXT NOT NULL
        )
    """)
        user_id = str(uuid.uuid4())
    except:
        connection.close()
        return "Already have an account"

def sign_in(username, password):
    connection = sqlite3.connect("gambling.db")

    try:
        row = connection.execute(
            """
            SELECT id, username, password_hash
            FROM users
            WHERE username = ?
            """,
            (username,)
        ).fetchone()

        if row is None:
            return None

        try:
            password_hasher.verify(row[2], password)
        except VerifyMismatchError:
            return None

        return row[0]

    finally:
        connection.close()
    
