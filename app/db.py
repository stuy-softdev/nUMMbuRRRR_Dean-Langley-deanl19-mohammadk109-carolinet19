import sqlite3

DB_FILE = "music.db"

def init_db() -> None:
    """Create the database tables if they do not exist.

    Parameters:
        None

    Returns:
        None
    """
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS artists (artist_id INTEGER PRIMARY KEY, name TEXT UNIQUE, country TEXT, picture_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS songs (song_id INTEGER PRIMARY KEY, artist_id INTEGER REFERENCES artists(artist_id), title TEXT, lyrics TEXT, preview_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS rounds (round_id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(user_id), song_id INTEGER REFERENCES songs(song_id), guess TEXT, is_correct INTEGER, round_time TEXT)")
    db.commit()
    db.close()

def get_user_id(username: str) -> int | None:
    """Fetch a user's ID by username.

    Parameters:
        username (str): Username to look up.

    Returns:
        int | None: The user's ID, or None if the user does not exist.
    """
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

def add_user(username: str, password: str) -> bool:
    """Add a user if the username is not already taken.

    Parameters:
        username (str): Username for the new account.
        password (str): Password for the new account.

    Returns:
        bool: True if the user was added, otherwise False.
    """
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

def check_login(username: str, password: str) -> int | None:
    """Check a username and password against the users table.

    Parameters:
        username (str): Username to check.
        password (str): Password to check.

    Returns:
        int | None: The matching user ID, or None if login fails.
    """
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

def add_artist(name: str, country: str | None, picture_url: str | None) -> int:
    """Add an artist if needed and return its ID.

    Parameters:
        name (str): Artist name.
        country (str | None): Artist country, if known.
        picture_url (str | None): Artist picture URL, if known.

    Returns:
        int: The existing or newly created artist ID.
    """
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

def add_song(data: list[str] | dict[str, str]) -> None:
    """Add a song and its artist to the database.

    Parameters:
        data (list[str] | dict[str, str]): Song data. Lists use
            [artist_name, title, preview_url, lyrics]. Dictionaries may use
            the API keys Track_name, Artist_name, Preview, Art and optional lyrics.

    Returns:
        None
    """
    if isinstance(data, dict):
        artist_name = data.get("Artist_name") or data.get("artist_name") or data.get("name")
        title = data.get("Track_name") or data.get("title")
        preview_url = data.get("Preview") or data.get("preview_url")
        lyrics = data.get("lyrics") or ""
        picture_url = data.get("Art") or data.get("picture_url")
    else:
        artist_name = data[0]
        title = data[1]
        preview_url = data[2]
        lyrics = data[3]
        picture_url = None

    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    artist_id = add_artist(artist_name, None, picture_url)
    insert_song(artist_name, title, lyrics, preview_url)
    c.execute("UPDATE songs SET artist_id = ? WHERE title = ? AND artist_id IS NULL", (artist_id, title))
    db.commit()
    db.close()

def insert_song(artist_name: str, title: str, lyrics: str, preview_url: str) -> bool | None:
    """Insert a song row.

    Parameters:
        artist_name (str): Artist name (used by add_song to associate the artist).
        title (str): Song title.
        lyrics (str): Song lyrics.
        preview_url (str): URL for the song preview.

    Returns:
        bool | None: False on an integrity error; otherwise None.
    """
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    try:
        c.execute("INSERT INTO songs (title, lyrics, preview_url) VALUES (?, ?, ?)", (title, lyrics, preview_url))
        db.commit()
    except sqlite3.IntegrityError:
        return False
    finally:
        db.close()

def get_song(song_id: int) -> dict | None:
    """Fetch a song and its artist information.

    Parameters:
        song_id (int): ID of the song to fetch.

    Returns:
        dict | None: Song and artist details, or None if the song does not exist.
    """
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

def get_random_song(user_id: int | None = None) -> dict | None:
    """Fetch a random song, optionally excluding songs played by a user.

    Parameters:
        user_id (int | None): User ID used to exclude previously played songs.

    Returns:
        dict | None: A random song with artist details, or None if none is available.
    """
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

def add_round(user_id: int, song_id: int, guess: str, is_correct: int) -> None:
    """Add one played round and use the database time for it.

    Parameters:
        user_id (int): ID of the user who played.
        song_id (int): ID of the song guessed.
        guess (str): The user's submitted guess.
        is_correct (int): 1 if correct, otherwise 0.

    Returns:
        None
    """
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("INSERT INTO rounds (user_id, song_id, guess, is_correct, round_time) VALUES (?, ?, ?, ?, datetime('now'))", (user_id, song_id, guess, is_correct))
    db.commit()
    db.close()

def get_rounds(user_id: int) -> list[dict]:
    """Fetch a user's past guesses in most-recent-first order.

    Parameters:
        user_id (int): ID of the user whose rounds to fetch.

    Returns:
        list[dict]: The user's past round records.
    """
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

def get_score(user_id: int) -> tuple[int, int]:
    """Calculate a user's score.

    Parameters:
        user_id (int): ID of the user whose score to calculate.

    Returns:
        tuple[int, int]: A tuple in the form (number correct, number played).
    """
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
