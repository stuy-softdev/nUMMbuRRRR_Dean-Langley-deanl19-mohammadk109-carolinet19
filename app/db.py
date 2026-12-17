import sqlite3

DB_FILE = "music.db"

def init_db():
    # Creates the tables if they don't exist already
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS artists (artist_id INTEGER PRIMARY KEY, name TEXT, country TEXT, picture_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS songs (song_id INTEGER PRIMARY KEY, artist_id FOREIGN KEY, title TEXT, lyrics TEXT, preview_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS rounds (round_id INTEGER PRIMARY KEY, user_id FOREIGN KEY, song_id FOREIGN KEY, guess TEXT, is_correct INTEGER, round_time TEXT)")
    db.commit()
    db.close()

def get_user_id(username):
    # Helper function to fetch a user_id given a username.
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    c = db.cursor()
    c.execute("SELECT user_id FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    db.close()
    return row["user_id"] if row else None

def add_user(username, password):
    # Adds a user. Returns false if the username is already taken, returns true otherwise
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()

def check_login(username, password):
    # Returns true if the username/password match a user, returns false otherwise
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    c = db.cursor()et_
    c.execute("SELECT password FROM users WHERE username = ?", (username,))
    row = c.fetchone()
    db.close()

    if row and row["password"] == password:
        return True
    return False

def add_artist(name, country, picture_url):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO artists (name, country, picture_url) VALUES (?, ?, ?)", (name, country, picture_url))
        db.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close

def add_song(artist_name, title, lyrics, preview_url):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO songs (title, lyrics, preview_url) VALUES (?, ?, ?)", (title, lyrics, preview_url))
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close

def add_round(guess, is_correct, round_time):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO rounds ()")
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close
'''
data should be formatted in the following manner:
    data[0] - artist_name
    data[1] - song_name
    data[2] - preview url
    data[3] - lyrics
This function should add all of these to the database.
'''
def add_song(data: list[str]) -> None:
    return
