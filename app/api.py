from pprint import pp
import urllib.request
import urllib.parse
import json
# import pycurl
from io import BytesIO
import requests
import time
import unicodedata
from pathlib import Path

# Modules
import db

# Keys and IDs
jamendo_client_id: str = None
jamendo_client_secret: str = None
def load_keys() -> bool:
    global jamendo_client_id, jamendo_client_secret

    jamendo_client_id = None
    jamendo_client_secret = None
    try:
        key_path = Path(__file__).resolve().parent / "keys" / "key0"
        with key_path.open("r", encoding="utf-8") as file:
            keys = [line.strip() for line in file.read().splitlines()]
    except (OSError, UnicodeError):
        return False

    if len(keys) != 2 or not all(keys):
        return False

    jamendo_client_id, jamendo_client_secret = keys
    return True

# Unicode normalize
def universal_normalize(text: str) -> str:
    # 1. NFKC standardizes character widths, compatibility forms, and ligatures
    # 2. casefold() handles aggressive, language-aware lowercasing
    # 3. A second NFKC ensures any newly folded characters are also canonical
    return unicodedata.normalize('NFKC', unicodedata.normalize('NFKC', text).casefold())

# Getting a jamendo song

def get_jamendo_song(song_id: int) -> dict[str, str] | None:
    '''Fetch a song from jamendo.

    Parameters:
        song_id (int): the identification of a specific song

    Returns:
        dict[str, str] | None: track data formatted like the other track dicts,
            or None if Jamendo returned no matching track
    '''
    url = "https://api.jamendo.com/v3.0/tracks/"
    params = {
        "client_id": jamendo_client_id,
        "format": "json",
        "id": song_id,
        "audioformat": "mp32",  # Options: mp31 (96kbps), mp32 (VBR), ogg, flac
    }
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()
    results = data.get("results", [])
    if not results:
        return None

    track = results[0]
    return {
        "Track_name": track["name"],
        "Artist_name": track["artist_name"],
        "Preview": track["audio"],
        "Art": track["image"],
    }

# Adding stuff to db from a playlist

def cache_playlist(playlist: list[dict[str, str]]) -> None:
    for entry in playlist:
        track = get_track(song['title'], song['artist'])
        # db.add_song(stuff)


# Getting the track info

def get_track(track_name: str, artist_name: str) -> dict[str, str] | None:
    response = requests.get(
        "https://api.deezer.com/search",
        params={"q": f"{track_name} {artist_name}".strip()},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("data", [])
    if results is None:
        return None
    track: dict | None = None
    for song in results:
        if(song['title'].casefold() == track_name.casefold()):
            if(track is None):
                track = song
            if(song['artist']['name'].casefold() == artist_name.casefold()):
                track = song
                break
    if track is not None:
        return {
            'Track_name': track['title'],
            'Artist_name': track['artist']['name'],
            'Preview': track['preview'],
            'Art': track['album']['cover_big']
        }

    return None

# Lyric searching functions

def getLyrics(track_name: str, artist_name: str) -> str | None:
    response = requests.get(
        "https://lrclib.net/api/search",
        params={"q": f"{ track_name.casefold() } { artist_name.casefold() }"},
        timeout=10,
    )
    response.raise_for_status()
    search = response.json()

    # Declare lyrics here so it's in function scope
    lyrics: str = None
    # print(search[0])
    song = search[0]
    if song is not None: lyrics = song['plainLyrics']
    return lyrics or None

if __name__ == "__main__":
    print(getLyrics("Buffer", "Empty old City"))
    print(getLyrics("overdose", "natori"))
    print(getLyrics("speed", "natori"))
