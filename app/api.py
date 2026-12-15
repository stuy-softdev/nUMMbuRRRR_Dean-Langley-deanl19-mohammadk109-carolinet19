from pprint import pp
import urllib.request
import urllib.parse
import json
import pycurl
from io import BytesIO
import requests
import time
import unicodedata

# Unicode normalize
def universal_normalize(text: str) -> str:
    # 1. NFKC standardizes character widths, compatibility forms, and ligatures
    # 2. casefold() handles aggressive, language-aware lowercasing
    # 3. A second NFKC ensures any newly folded characters are also canonical
    return unicodedata.normalize('NFKC', unicodedata.normalize('NFKC', text).casefold())

# Finding playlists from spotify

def cache_playlist(link: str) -> None:
    return

# Getting the track previews

def get_track_preview(track_name: str, artist_name: str) -> dict | None:
    response = requests.get(
        "https://api.deezer.com/search",
        params={"q": f"{track_name} {artist_name}".strip()},
        timeout=10,
    )
    response.raise_for_status()
    results = response.json().get("data", [])
    if results is None:
        return None
    track: dict = None
    for song in results:
        if(song['title'].casefold() == track_name.casefold()):
            if(track is None):
                track = song
            if(song['artist']['name'].casefold() == artist_name.casefold()):
                track = song
                break
    print(track)
    if track is None: return None
    return {
        "title": track["title"],
        "artist": track["artist"]["name"],
        "duration": track["duration"],
        "preview_url": track["preview"],
    }

# Lyric searching functions

def getLyrics(track_name: str, artist_name: str) -> str | None:
    response = requests.get(
        "https://lrclib.net/api/search",
        params={"q": track_name},
        timeout=10,
    )
    response.raise_for_status()
    search = response.json()

    # Declare lyrics here so it's in function scope
    lyrics: str = None
    for song in search:
        if(song['trackName'].casefold() == track_name.casefold()):
            if(lyrics is None):
                lyrics = song['plainLyrics']
            if(song['artistName'].casefold() == artist_name.casefold()):
                lyrics = song['plainLyrics']
                break
    return lyrics or None

if __name__ == "__main__":
    print(getLyrics("Buffer", "Empty old City"))
    print(get_track_preview("Buffer", "Empty old City"))
    
