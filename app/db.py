import sqlite3

DB_FILE = "music.db"

def init_db():
    # Creates the tables  they don't exist already
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS artists (artist_id INTEGER PRIMARY KEY, name TEXT UNIQUE, country TEXT, picture_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS songs (song_id INTEGER PRIMARY KEY, artist_id INTEGER REFERENCES artists(artist_id), title TEXT, lyrics TEXT, preview_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS rounds (round_id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(user_id), song_id INTEGER REFERENCES songs(song_id), guess TEXT, is_correct INTEGER, round_time TEXT)")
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
    if row:
        return row["user_id"]
    else:
        return None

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
    # Returns the user_id if username/password match a user, returns None otherwise
    db = sqlite3.connect(DB_FILE)
    db.row_factory = sqlite3.Row
    c = db.cursor()
    c.execute("SELECT user_id FROM users WHERE username = ? AND password = ?", (username, password))
    row = c.fetchone()
    db.close()
    if row:
        return row[0]
    else:
        return None

def add_artist(name, country, picture_url):
    # Adds an artist if they aren't saved yet, returns the artist_id
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("SELECT artist_id FROM artists WHERE name = ?", (name,))
    row = c.fetchone()
    if row:
        artist_id = row[0]
    else:
        c.execute("INSERT INTO artists (name, country, picture_url) VALUES (?, ?, ?)", (name, country, picture_url))
        db.commit()
        c.execute("SELECT artist_id FROM artists WHERE name = ?", (name,))
        artist_id = c.fetchone()[0]
    db.close()
    return artist_id

'''
data should be formatted in the following manner:
    data[0] - artist_name
    data[1] - title
    data[2] - preview url
    data[3] - lyrics
'''
def add_song(data: list[str]) -> None:
    # Adds the song to the db, and if the artist is new, we also add it
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    artist_id = add_artist(data[0], None, None)
    insert_song(data[0], data[1], data[3], data[2])
    c.execute("UPDATE songs SET artist_id = ? WHERE title = ? AND artist_id IS NULL", (artist_id, data[1]))
    db.commit()
    db.close()

def insert_song(artist_name, title, lyrics, preview_url):
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO songs (title, lyrics, preview_url) VALUES (?, ?, ?)", (title, lyrics, preview_url))
        db.commit()
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()

def get_song(song_id):
    # Returns a dictionary with the song/artist info, returns none if it doesn't exist
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("""
        SELECT songs.song_id, songs.title, songs.lyrics, songs.preview_url, artists.name, artists.country, artists.picture_url
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        WHERE songs.song_id = ?
    """, (song_id,))
    row = c.fetchone()
    db.close()
    if row:
        return{
            "song_id": row[0],
            "title": row[1],
            "lyrics": row[2],
            "preview_url": row[3],
            "name": row[4],
            "country": row[5],
            "picture_url": row[6]
        }
    else:
        return None

def get_random_song(user_id=None):
    # Returns a random song that the user hasn't already played
    # Any song works if the user_id=None (the user isn't logged in)
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    if user_id is None:
        c.execute("SELECT song_id FROM songs ORDER BY RANDOM() LIMIT 1")
    else:
        c.execute("""
            SELECT song_id FROM songs
            WHERE song_id NOT IN (SELECT song_id FROM rounds WHERE user_id = ?)
            ORDER BY RANDOM() LIMIT 1
        """, (user_id,))
    row = c.fetchone()
    db.close()
    if row:
        return get_song(row[0])
    else:
        return None

def add_round(user_id, song_id, guess, is_correct):
    # Adds a round, filling in the time itself
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("INSERT INTO rounds (user_id, song_id, guess, is_correct, round_time) VALUES (?, ?, ?, ?, datetime('now'))", (user_id, song_id, guess, is_correct))
    db.commit()
    db.close()

def get_rounds(user_id):
    # Returns the users past guesses as a list of dictionaries
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("""
        SELECT songs.title, rounds.guess, rounds.is_correct, rounds.round_time
        FROM rounds
        JOIN songs ON rounds.song_id = songs.song_id
        WHERE rounds.user_id = ?
        ORDER BY rounds.round_id DESC
    """, (user_id,))
    rows = c.fetchall()
    db.close()
    result = []
    for row in rows:
        result.append({
            "title": row[0],
            "guess": row[1],
            "is_correct": row[2],
            "round_time": row[3]
        })
    return result

def get_score(user_id):
    # Returns the users score in a tuple in the form (number correct, number played)
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("SELECT is_correct FROM rounds WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    db.close()
    correct = 0
    played = 0
    for row in rows:
        played += 1
        if(row[0] == 1):
            correct += 1
    return (correct, played)
