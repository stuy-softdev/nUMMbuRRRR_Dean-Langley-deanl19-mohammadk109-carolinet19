from pprint import pp
import urllib.request
import urllib.parse
import json
import pycurl
from io import BytesIO
import requests
import time


def get_track_preview(query: str) -> dict | None:
  resp = requests.get(
      "https://api.deezer.com/search",
      params={"q": query, "limit": 1},
      timeout=10,
  )
  resp.raise_for_status()
  results = resp.json().get("data", [])
  if not results:
    return None

  track = results[0]
  return {
      "title": track["title"],
      "artist": track["artist"]["name"],
      "duration": track["duration"],
      "preview_url": track["preview"],
  }

# Lyric searching functions

def search_lrclib(query: str) -> str:
    return f"https://lrclib.net/api/search?q={ query }"

def getLyrics(song_name: str, artist_name: str) -> str:
    URL: str = search_lrclib(song_name)
    req: Request = urllib.request.Request(
        URL, headers={"User-Agent": "Mozilla/5.0"}
    )
    lyrics: str = None
    with urllib.request.urlopen(req) as response:
        search = json.loads(response.read().decode("utf-8"))
        for song in search:
            if(song['trackName'] == song_name):
                if(not lyrics):
                    lyrics = song['plainLyrics']
                if(song['artistName'] == artist_name):
                    lyrics = song['plainLyrics']
                    break
    return lyrics or None

if __name__ == "__main__":
    print(getLyrics("Buffer", "Empty old City"))
