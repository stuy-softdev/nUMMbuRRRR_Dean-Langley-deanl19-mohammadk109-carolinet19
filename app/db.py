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
    c.execute("CREATE TABLE IF NOT EXISTS artists (artist_id INTEGER PRIMARY KEY, name TEXT UNIQUE, picture_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS songs (song_id INTEGER PRIMARY KEY, artist_id INTEGER REFERENCES artists(artist_id), title TEXT, lyrics TEXT, preview_url TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS user_songs (user_id INTEGER REFERENCES users(user_id), song_id INTEGER REFERENCES songs(song_id), UNIQUE (user_id, song_id))")
    c.execute("CREATE TABLE IF NOT EXISTS rounds (round_id INTEGER PRIMARY KEY, user_id INTEGER REFERENCES users(user_id), song_id INTEGER REFERENCES songs(song_id), guess TEXT, is_correct INTEGER, round_time TEXT)")
    artist_columns = {row[1] for row in c.execute("PRAGMA table_info(artists)").fetchall()}
    if "country" in artist_columns:
        c.execute("ALTER TABLE artists DROP COLUMN country")
    add_user("anniejumpcannon", "Betelgeuse")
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

def add_artist(name: str, picture_url: str | None) -> int:
    """Add an artist if needed and return its ID.

    Parameters:
        name (str): Artist name.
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
        c.execute("INSERT INTO artists (name, picture_url) VALUES (?, ?)", (name, picture_url))
        db.commit()
        c.execute("SELECT artist_id FROM artists WHERE name = ?", (name,))
        artist_id = c.fetchone()[0]
    db.close()
    return artist_id

def add_song_old(data: dict[str, str]) -> None:
    """Fetch lyrics and add a song and its artist to the database.

    Parameters:
        data (dict[str, str]): Track data returned by api.get_track.

    Returns:
        None
    """
    import api

    lyrics: str | None = api.getLyrics(data["Track_name"], data["Artist_name"])
    artist_id = add_artist(data["Artist_name"], data["Art"])
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute(
        "INSERT INTO songs (artist_id, title, lyrics, preview_url) VALUES (?, ?, ?, ?)",
        (artist_id, data["Track_name"], lyrics, data["Preview"]),
    )
    db.commit()
    db.close()

def add_song(data: dict[str, str], user_id: int) -> None:
    """Fetch lyrics, add a song and its artist if they are new, and link the song to a user.

    Parameters:
        data (dict[str, str]): Track data returned by api.get_track.
        user_id (int): ID of the user adding the song.

    Returns:
        None
    """
    import api

    artist_id = add_artist(data["Artist_name"], data["Art"])
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()

    # checks if song is already saved
    c.execute("SELECT song_id FROM songs WHERE artist_id = ? AND title = ?", (artist_id, data["Track_name"]))
    row = c.fetchone()
    if row:
        song_id = row[0]
    else:
        lyrics = api.getLyrics(data["Track_name"], data["Artist_name"])
        c.execute(
            "INSERT INTO songs (artist_id, title, lyrics, preview_url) VALUES (?, ?, ?, ?)",
            (artist_id, data["Track_name"], lyrics, data["Preview"]),
        )
        song_id = c.lastrowid

    # link it to the user, unless they already added it
    c.execute("SELECT 1 FROM user_songs WHERE user_id = ? AND song_id = ?", (user_id, song_id))
    if c.fetchone() is None:
        c.execute("INSERT INTO user_songs (user_id, song_id) VALUES (?, ?)", (user_id, song_id))

    db.commit()
    db.close()

def get_song(song_id: int) -> dict[str, str | None] | None:
    """Fetch a song using the track data format returned by api.get_track.

    Parameters:
        song_id (int): ID of the song to fetch.

    Returns:
        dict[str, str | None] | None: Track data and lyrics, or None if the song does not exist or is missing lyrics or a preview.
    """
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("""
        SELECT songs.title AS Track_name, artists.name AS Artist_name,
               songs.preview_url AS Preview, artists.picture_url AS Art,
               songs.lyrics AS Lyrics
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        WHERE songs.song_id = ?
    """, (song_id,))
    row = c.fetchone()
    db.close()
    if row:
        song = dict(zip(("Track_name", "Artist_name", "Preview", "Art", "Lyrics"), row))
        if not song["Lyrics"] or not song["Lyrics"].strip() or not song["Preview"] or not song["Preview"].strip():
            return None
        return song
    else:
        return None

def getTracks(username: str) -> list[dict[str, str]]:
    """Fetch every track a user has added.

    Parameters:
        username (str): Username of the user whose tracks to fetch.

    Returns:
        list[dict]: The user's tracks in the same format as get_song, or an empty list if the user does not exist.
    """
    user_id = get_user_id(username)
    if user_id is None:
        return []

    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("SELECT song_id FROM user_songs WHERE user_id = ?", (user_id,))
    rows = c.fetchall()
    db.close()

    tracks = []
    for row in rows:
        song = get_song(row[0])
        if song is not None:
            tracks.append(song)
    return tracks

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
        c.execute("SELECT song_id FROM songs WHERE TRIM(lyrics) != '' AND TRIM(preview_url) != '' ORDER BY RANDOM() LIMIT 1")
    else:
        c.execute("""
            SELECT song_id FROM songs
            WHERE song_id NOT IN (SELECT song_id FROM rounds WHERE user_id = ?)
            AND TRIM(lyrics) != '' AND TRIM(preview_url) != ''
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

def get_lyrics(title: str, artist_name: str) -> str | None:
    """Fetch the lyrics for a song by its title and artist.

    Parameters:
        title (str): Song title.
        artist_name (str): Artist name.

    Returns:
        str | None: The song's lyrics, or None if the song is not saved.
    """
    db = sqlite3.connect(DB_FILE)
    c = db.cursor()
    c.execute("""
        SELECT songs.lyrics
        FROM songs
        JOIN artists ON songs.artist_id = artists.artist_id
        WHERE LOWER(songs.title) = LOWER(?) AND LOWER(artists.name) = LOWER(?)
    """, (title, artist_name))
    row = c.fetchone()
    db.close()
    if row:
        return row[0]
    else:
        return None
