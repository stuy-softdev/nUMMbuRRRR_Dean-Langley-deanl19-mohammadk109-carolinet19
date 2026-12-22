'''
nUMMbuRRRR
Main Ownership: 67diddyblud
Honorable mentions: Caroline
Debugger: Ehan
Description: handles flask, js, and jinja coordination
Time spent: 30h (collectively)
'''

import os
import db

from flask import Flask
from flask import redirect
from flask import render_template
from flask import request
from flask import session
from flask import url_for

import api
import functions


app = Flask(__name__)
app.secret_key = os.urandom(32)

# Jamendo songs
Burnin_Star: int = 1378740
The_Heat: int = 1309301
Fashion: int = 2340419
Wish_You_Were_Here: int = 1214935


@app.before_request
def check_api_keys():
    if app.config.get("API_KEYS_ERROR"):
        return render_template("error.html"), 503


def get_fresh_track(user_id):
    """Choose a song from the database and fetch a fresh Deezer preview URL."""
    track = db.get_random_song(user_id)

    if track is None:
        return None

    try:
        fresh_track = api.get_track(
            track["Track_name"],
            track["Artist_name"]
        )
    except Exception as error:
        app.logger.warning("Could not refresh game track: %s", error)
        return None

    if fresh_track is None or not fresh_track.get("Preview"):
        return None

    return fresh_track


def save_game_track(track):
    """store current song and its fresh preview in the user's session."""
    session["answer"] = track["Track_name"]
    session["artist"] = track["Artist_name"]
    session["preview"] = track["Preview"]
    print("CURRENT GAME SONG:", track["Track_name"])
    print("CURRENT GAME ARTIST:", track["Artist_name"])
    print("GAME AUDIO URL:", track["Preview"])


def get_current_game_track(user_id):
    """refresh the active song URL each time the game page is loaded."""
    answer = session.get("answer")
    artist = session.get("artist")
    if answer and artist:
        try:
            fresh_track = api.get_track(answer, artist)
        except Exception as error:
            app.logger.warning(
                "Could not refresh current game preview: %s",
                error
            )
            fresh_track = None

        if fresh_track and fresh_track.get("Preview"):
            save_game_track(fresh_track)
            return fresh_track

    session.pop("answer", None)
    session.pop("artist", None)
    session.pop("preview", None)

    track = get_fresh_track(user_id)

    if track:
        save_game_track(track)

    return track


def get_home_playlist(username: str) -> list[dict]:
    """Load the user's saved songs and refresh their preview URLs."""
    saved_tracks = db.getTracks(username)

    for saved_track in saved_tracks:
        try:
            fresh_track = api.get_track(
                saved_track["Track_name"],
                saved_track["Artist_name"]
            )

        except Exception as error:
            app.logger.warning(
                "Could not refresh preview for %s: %s",
                saved_track.get("Track_name", "unknown track"),
                error
            )
            fresh_track = None

        if fresh_track and fresh_track.get("Preview"):
            saved_track["Preview"] = fresh_track["Preview"]
            saved_track["Art"] = (
                fresh_track.get("Art") or saved_track.get("Art")
            )

    return saved_tracks


@app.route("/")
def index():
    if "username" in session:
        return redirect(url_for("home"))

    jamendo_track: dict[str, str] | None = api.get_jamendo_song(
        Burnin_Star
    )

    return render_template(
        "index.html",
        jamendo_track=jamendo_track
    )


@app.route("/home", methods=["GET", "POST"])
def home():
    if "username" not in session:
        return redirect(url_for("index"))

    playlist_error = ""

    if request.method == "POST":
        track_title = request.form.get("track_title", "").strip()
        artist_name = request.form.get("artist_name", "").strip()

        if not track_title or not artist_name:
            playlist_error = "Enter both a song title and an artist."

        else:
            try:
                track = api.get_track(track_title, artist_name)

                if not track or not track.get("Preview"):
                    playlist_error = (
                        "We couldn't find a playable preview for that song."
                    )

                else:
                    db.add_song(track, session["user_id"])

                    return redirect(
                        url_for("home", added=1)
                    )

            except Exception as error:
                app.logger.exception(
                    "Unable to add a playlist song: %s",
                    error
                )

                playlist_error = (
                    "The song couldn't be added right now. Please try again."
                )

    playlist = get_home_playlist(session["username"])

    return render_template(
        "home.html",
        playlist=playlist,
        playlist_error=playlist_error,
        playlist_added=request.args.get("added") == "1"
    )


def render_auth_page(template_name: str, **context):
    jamendo_track = api.get_jamendo_song(Wish_You_Were_Here)

    return render_template(
        template_name,
        jamendo_track=jamendo_track,
        **context
    )


@app.route("/game", methods=["GET", "POST"])
def game():
    if "username" not in session:
        return redirect(url_for("index"))

    error = ""
    correct_answer = -1

    if request.method == "POST" and "playlist_input" in request.form:

        raw_input = request.form.get(
            "playlist_input",
            ""
        ).strip()

        song_parts = [
            part.strip()
            for part in raw_input.split(",", maxsplit=1)
        ]

        if len(song_parts) != 2 or not all(song_parts):
            error = (
                "Enter a song title and artist separated by a comma."
            )

        else:
            song_title, artist_name = song_parts

            try:
                new_song = api.get_track(
                    song_title,
                    artist_name
                )

                if not new_song or not new_song.get("Preview"):
                    error = (
                        "We couldn't find a playable preview for that song."
                    )

                else:
                    db.add_song(
                        new_song,
                        session["user_id"]
                    )

                    return redirect(
                        url_for("home", added=1)
                    )

            except Exception as exception:
                app.logger.exception(
                    "Could not add song from game page: %s",
                    exception
                )

                error = (
                    "The song couldn't be added right now. Please try again."
                )

    track = get_current_game_track(session["user_id"])

    if track is None:
        return render_template(
            "game.html",
            track=None,
            error=error or "Could not load a song preview. Please try again.",
            correctAnswer=correct_answer
        )

    if request.method == "POST" and "playlist_input" not in request.form:

        guess = request.form.get("guess", "").strip()

        if not guess:
            error = "Enter a guess!"

        elif guess.casefold() == session["answer"].casefold():

            error = "Correct! Loading another song."
            correct_answer = "True"

            next_track = get_fresh_track(session["user_id"])

            if next_track is None:
                session.pop("answer", None)
                session.pop("artist", None)
                session.pop("preview", None)

                return render_template(
                    "game.html",
                    track=None,
                    error=(
                        "You got it! There are no more playable "
                        "songs available right now."
                    ),
                    correctAnswer=correct_answer
                )

            save_game_track(next_track)
            track = next_track

        else:
            error = "Wrong! Try again."
            correct_answer = "False"

    return render_template(
        "game.html",
        track=track,
        error=error,
        correctAnswer=correct_answer
    )


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        if not username or not password:
            return render_auth_page(
                "login.html",
                error="Enter your username and password.",
                username=username
            )

        user_id = functions.check_login(
            username,
            password
        )

        if user_id is not None:

            session.clear()
            session["user_id"] = user_id
            session["username"] = username

            track = api.get_track(
                "Blank Space",
                "Taylor Swift"
            )

            if track is None:
                app.logger.warning(
                    "Could not find Blank Space by Taylor Swift."
                )

            else:
                db.add_song(
                    track,
                    session["user_id"]
                )

            return redirect(url_for("home"))

        return render_auth_page(
            "login.html",
            error="Incorrect username or password.",
            username=username
        )

    return render_auth_page("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        username = request.form.get(
            "username",
            ""
        ).strip()

        password = request.form.get(
            "password",
            ""
        )

        confirm_password = request.form.get(
            "confirm_password",
            ""
        )

        if not username or not password.strip() or not confirm_password:
            return render_auth_page(
                "register.html",
                error="Fill in all fields.",
                username=username
            )

        if password != confirm_password:
            return render_auth_page(
                "register.html",
                error="Passwords do not match.",
                username=username
            )

        if not functions.user_registered(username, password):
            return render_auth_page(
                "register.html",
                error="This username already exists.",
                username=username
            )

        return redirect(url_for("login"))

    return render_auth_page("register.html")


if __name__ == "__main__":

    app.config["API_KEYS_ERROR"] = not api.load_keys()

    if app.config["API_KEYS_ERROR"]:
        app.logger.error(
            "Could not load API keys from the key file."
        )

    else:
        db.init_db()

    app.debug = True
    app.run()
