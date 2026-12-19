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
import db
import functions


app = Flask(__name__)
app.secret_key = os.urandom(32)

db.init_db()

def check_track(track):
    fields = ["Track_name", "Artist_name", "Preview", "Art"]
    results = []

    for field in fields:
        found = track is not None and bool(track.get(field))
        results.append({
            "field": field,
            "found": found
        })
    return results

@app.route("/")
def index():
    # If user is logged in, show the welcome/logout page
    if "username" in session:
        return render_template('home.html')
    else:
    # Otherwise, show the landing page with the Login / Create account buttons
        return render_template('index.html')

@app.route("/home")
def home():
    # If user is logged in
    if "username" in session:
        return render_template('home.html')
    else:
    # Otherwise, show the landing page with the Login / Create account buttons
        return render_template('index.html')

@app.route("/game", methods=["GET", "POST"])
def game():
    if "username" not in session:
        return render_template("index.html")

    error = ""
    track_checks = []

    # Getting POST request (adding song)
    if request.method == "POST":
        raw_input = request.form.get("playlist_input", "")

        song_input = [
            part.strip()
            for part in raw_input.split(",", maxsplit=1)
        ]

        # check input before accessing the list
        if len(song_input) != 2 or not all(song_input):
            error = 'Input song and artist as: "Song, Artist"'

        else:
            track = api.get_track(song_input[0], song_input[1])

            # check found information
            track_checks = check_track(track)

            if track is None:
                error = "Could not find that song and artist."

            # only save tracks with all required information
            elif all(item["found"] for item in track_checks):
                db.add_song(track, session["user_id"])
                error = "Track successfully added!"

            else:
                error = "Track was found, but some information is missing."

    # load songs from database
    track_list = db.getTracks(session["username"])

    return render_template(
        "game.html",
        error=error,
        track_list=track_list,
        track_checks=track_checks
    )

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        #spaces can be part of password but needs to be stripped from username
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if not username or not password:
            return render_template("login.html", error="Enter your username and password.", username=username)

        user_id = functions.check_login(username, password)
        if user_id is not None:
            #clear old session before signing in as this user
            session.clear()
            session["user_id"] = user_id
            session["username"] = username
            return redirect(url_for("home"))
        return render_template("login.html", error="Incorrect username or password.", username=username)

    return render_template("login.html")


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
            return render_template("register.html", error="Fill in all fields.", username=username)

        if password != confirm_password:
            return render_template("register.html", error="Passwords do not match.", username=username)

        if not functions.user_registered(username, password):
            return render_template("register.html", error="This username already exists.", username=username)

        return redirect(url_for("login"))

    return render_template("register.html")

if __name__ == "__main__":
    app.debug = True
    app.run()
