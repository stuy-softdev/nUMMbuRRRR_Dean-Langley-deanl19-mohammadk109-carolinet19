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

db.init_db()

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

        else:
            error = "Wrong! Try again."

    track = {"Preview": session["preview"]}

    return render_template(
        "game.html",
        track=track,
        error=error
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
