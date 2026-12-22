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
    track = db.get_random_song(user_id)

    if track is None:
        return None
    #updated preview url
    fresh_track = api.get_track(
        track["Track_name"],
        track["Artist_name"]
    )

    if fresh_track is None or not fresh_track.get("Preview"):
        return None

    return fresh_track

@app.route("/")
def index():
    # If user is logged in, show the welcome/logout page
    if "username" in session:
        jamendo_track: dict[str, str] | None = api.get_jamendo_song(The_Heat)
        return render_template('home.html', jamendo_track=jamendo_track)
    else:
    # Otherwise, show the landing page with the Login / Create account buttons
        jamendo_track: dict[str, str] | None = api.get_jamendo_song(Burnin_Star)
        return render_template('index.html', jamendo_track=jamendo_track)

@app.route("/home")
def home():
    # If user is logged in
    if "username" in session:
        jamendo_track: dict[str, str] | None = api.get_jamendo_song(The_Heat)
        return render_template('home.html', jamendo_track=jamendo_track)
    else:
    # Otherwise, show the landing page with the Login / Create account buttons
        jamendo_track: dict[str, str] | None = api.get_jamendo_song(Burnin_Star)
        return render_template('index.html', jamendo_track=jamendo_track)

def render_auth_page(template_name: str, **context: str):
    jamendo_track = api.get_jamendo_song(Wish_You_Were_Here)
    return render_template(template_name, jamendo_track=jamendo_track, **context)





@app.route("/game", methods=["GET", "POST"])
def game():
    if "username" not in session:
        return redirect(url_for("index"))

    error = ""

    if "answer" not in session:
        track = get_fresh_track(session["user_id"])

        if track is None:
            return render_template(
                "game.html",
                track=None,
                error="Could not load a song preview. Please try again."
            )

        session["answer"] = track["Track_name"]
        session["preview"] = track["Preview"]
        session["artist"] = track["Artist_name"]

    if request.method == "POST":
        guess = request.form.get("guess", "").strip()

        if not guess:
            error = "Enter a guess!"

        elif guess.casefold() == session["answer"].casefold():
            error = "Correct! Loading another song."

            track = get_fresh_track(session["user_id"])

            if track is None:
                session.pop("answer", None)
                session.pop("preview", None)

                return render_template(
                    "game.html",
                    track=None,
                    error="Could not load another song preview."
                )

            session["answer"] = track["Track_name"]
            session["preview"] = track["Preview"]
            session["artist"] = track["Artist_name"]

        else:
            error = "Wrong! Try again."

    track = {
        "Preview": session["preview"],
        "Lyrics": db.get_lyrics(session["answer"], session["artist"]),
    }

    return render_template(
        "game.html",
        track=track,
        error=error
    )

    jamendo_track: dict[str, str] | None = api.get_jamendo_song(Burnin_Star)
    return render_template('index.html', jamendo_track=jamendo_track)
    # Otherwise, load game
    track_list: list[dict[str, Any]] = []

    error: str = ""
    correct_answer: str = ""

    # Getting POST req (adding song)
    if request.method == "POST":
        if "song-guess" in request.form:
            guess: str = request.form.get("song-guess", "").strip()
            current_song: str = session.get("current_track_name", "")
            if current_song and guess.casefold() == current_song.casefold():
                correct_answer = current_song
            elif current_song:
                error += f"Wrong! The song was {current_song}.\n"
        elif "playlist_input" in request.form:
            raw_input: str = request.form.get("playlist_input", "")
            song_input: list[str] = [part.strip() for part in raw_input.split(",", maxsplit=1)]
            if len(song_input) != 2 or not all(song_input):
                error += "Input song name and artist name as so: \"Song, Artist\"\n"
            else:
                track: dict[str, Any] | None = api.get_track(song_input[0], song_input[1])
                if track is None:
                    error += "Could not find that song and artist.\n"
                else:
                    print(f"Add this song to db: {track}")
                    db.add_song(track, session["user_id"])

    # Load songs from db into track_list
    track_list = db.getTracks(session["username"])
    for track in track_list:
        print(track['Track_name'])

    # Pick a random track
    random_track: dict[str, Any] = {"Preview": "", "Track_name": ""}
    if track_list:
        random_track = functions.get_random_track(track_list)
        session["current_track_name"] = random_track["Track_name"]
        print(f"This is the random track we picked: {random_track['Track_name']}")

    return render_template(
        "game.html",
        track=random_track,
        correctAnswer=correct_answer,
        error=error,
        jamendo_track=api.get_jamendo_song(The_Heat),
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        #spaces can be part of password but needs to be stripped from username
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_auth_page("login.html", error="Enter your username and password.", username=username)

        user_id = functions.check_login(username, password)
        if user_id is not None:
            #clear old session before signing in as this user
            session.clear()
            session["user_id"] = user_id
            session["username"] = username
            track = api.get_track("Blank Space", "Taylor Swift")
            if track is None:
                app.logger.warning("Could not find Blank Space by Taylor Swift.")
            else:
                db.add_song(track, session["user_id"])
            return redirect(url_for("home"))
        return render_auth_page("login.html", error="Incorrect username or password.", username=username)

    return render_auth_page("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        if not username or not password.strip() or not confirm_password:
            return render_auth_page("register.html", error="Fill in all fields.", username=username)

        if password != confirm_password:
            return render_auth_page("register.html", error="Passwords do not match.", username=username)

        if not functions.user_registered(username, password):
            return render_auth_page("register.html", error="This username already exists.", username=username)

        return redirect(url_for("login"))

    return render_auth_page("register.html")

if __name__ == "__main__":
    app.config["API_KEYS_ERROR"] = not api.load_keys()
    if app.config["API_KEYS_ERROR"]:
        app.logger.error("Could not load API keys from the key file.")
    else:
        db.init_db()

    app.debug = True
    app.run()
