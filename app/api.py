import requests
import unicodedata
from pathlib import Path
from typing import Any

# Keys and IDs
jamendo_client_id: str | None = None
jamendo_client_secret: str | None = None


def load_keys() -> bool:
    """Load the Jamendo client credentials from the key file.

    Returns:
        bool: True when both credentials are loaded, otherwise False.
    """
    global jamendo_client_id, jamendo_client_secret

    jamendo_client_id = None
    jamendo_client_secret = None
    try:
        key_path: Path = Path(__file__).resolve().parent / "keys" / "key0"
        with key_path.open("r", encoding="utf-8") as file:
            keys: list[str] = [line.strip() for line in file.read().splitlines()]
    except (OSError, UnicodeError):
        return False

    if len(keys) != 2 or not all(keys):
        return False

    jamendo_client_id, jamendo_client_secret = keys
    return True

# Unicode normalize
def universal_normalize(text: str) -> str:
    """Normalize text for consistent case-insensitive string matching.

    Args:
        text: The text to normalize.

    Returns:
        The text normalized with NFKC and Unicode case folding.
    """
    # 1. NFKC standardizes character widths, compatibility forms, and ligatures
    # 2. casefold() handles aggressive, language-aware lowercasing
    # 3. A second NFKC ensures any newly folded characters are also canonical
    return unicodedata.normalize('NFKC', unicodedata.normalize('NFKC', text).casefold())

# Getting a jamendo song

def get_jamendo_song(song_id: int) -> dict[str, str] | None:
    """Fetch a song from Jamendo.

    Args:
        song_id: The ID of the Jamendo track.

    Returns:
        Track data in the app's standard format, or None if Jamendo has no match.
    """
    url: str = "https://api.jamendo.com/v3.0/tracks/"
    params: dict[str, str | int | None] = {
        "client_id": jamendo_client_id,
        "format": "json",
        "id": song_id,
        "audioformat": "mp32",  # Options: mp31 (96kbps), mp32 (VBR), ogg, flac
    }
    response: requests.Response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data: dict[str, Any] = response.json()
    results: list[dict[str, Any]] = data.get("results", [])
    if not results:
        return None

    track: dict[str, Any] = results[0]
    return {
        "Track_name": track["name"],
        "Artist_name": track["artist_name"],
        "Preview": track["audio"],
        "Art": track["image"],
    }

# Adding stuff to db from a playlist

def cache_playlist(playlist: list[dict[str, str]]) -> None:
    """Fetch the tracks described by a playlist.

    Args:
        playlist: Entries containing ``title`` and ``artist`` keys.

    Note:
        This helper intentionally does not cache tracks because it has no
        target user ID.
    """
    for entry in playlist:
        get_track(entry["title"], entry["artist"])


# Getting the track info

def get_track(track_name: str, artist_name: str) -> dict[str, str] | None:
    """Find a matching track through the Deezer search API.

    Args:
        track_name: The title of the track.
        artist_name: The name of the track's artist.

    Returns:
        Track data in the app's standard format, or None if no match is found.
    """
    response: requests.Response = requests.get(
        "https://api.deezer.com/search",
        params={"q": f"{track_name} {artist_name}".strip()},
        timeout=10,
    )
    response.raise_for_status()
    results: list[dict[str, Any]] | None = response.json().get("data", [])
    if results is None:
        return None
    track: dict[str, Any] | None = None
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
    """Fetch plain lyrics for a track through LRCLIB.

    Args:
        track_name: The title of the track.
        artist_name: The name of the track's artist.

    Returns:
        Plain-text lyrics, or None if no lyrics are available.
    """
    response: requests.Response = requests.get(
        "https://lrclib.net/api/search",
        params={"q": f"{ track_name.casefold() } { artist_name.casefold() }"},
        timeout=10,
    )
    response.raise_for_status()
    search: list[dict[str, Any]] = response.json()

    if not search:
        return None

    song: dict[str, Any] = search[0]
    lyrics: str | None = song.get("plainLyrics")
    return lyrics or None

if __name__ == "__main__":
    print(getLyrics("Buffer", "Empty old City"))
    print(getLyrics("overdose", "natori"))
    print(getLyrics("speed", "natori"))
