import sqlite3
import random
from pathlib import Path
import random

DB_FILE: Path = Path("music.db")

def connect() -> sqlite3.Connection:
    """Open the database with foreign keys turned on.

    Parameters:
        None

    Returns:
        sqlite3.Connection: The database connection.
    """
    db: sqlite3.Connection = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row   # lets you do row["title"]
    db.execute("PRAGMA foreign_keys = ON")
    return db

def user_registered(username: str, password: str) -> bool:
    """Add a user if the username is not already taken.

    Parameters:
        username (str): Username for the new account.
        password (str): Password for the new account.

    Returns:
        bool: True if the user was added, otherwise False.
    """
    db: sqlite3.Connection = connect()
    try:
        db.execute("INSERT INTO users (username, password) VALUES (?, ?)",
                   (username, password))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()

def check_login(username: str, password: str) -> int | None:
    """Check a username and password against the users table.

    Parameters:
        username (str): Username to check.
        password (str): Password to check.

    Returns:
        int | None: The matching user ID, or None if login fails.
    """
    db: sqlite3.Connection = connect()
    row: sqlite3.Row | None = db.execute(
        "SELECT user_id FROM users WHERE username = ? AND password = ?",
        (username, password),
    ).fetchone()
    db.close()
    if row:
        return row["user_id"]
    else:
        return None

def get_random_track(track_list: list[dict[str, str]]) -> dict[str, str]:
    '''
    takes a given tracklist and returns a random tracklist

    Parameters:
        tracklist (list[dict[str,str]]): given tracklist

    Returns:
        dict[str,str]: random song from the tracklist
    '''
    return random.choice(track_list)
