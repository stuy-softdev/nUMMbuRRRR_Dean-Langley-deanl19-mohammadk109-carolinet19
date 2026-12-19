'''
nUMMbuRRRR
Main Ownership: 67diddyblud
Description: handles flask, js, and jinja coordination
Time spent: 5h
'''

import os
import db
import json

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
global correctAnswer
correctAnswer = -1
global currentSong
currentSong = 0

@app.route("/")
def index():
    # If user is logged in, show the welcome/logout page
    if "username" in session:
        return redirect(url_for("game"))
    else:
        # Otherwise, show the landing page with the Login / Create account buttons
        return render_template('login.html')

@app.route("/home")
def home():
    return render_template("home.html")

@app.route("/game", methods=["GET", "POST"])
def game():
    global currentSong
    global correctAnswer
    track_list = []
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Bubble", "Yorushika"))
    songGuess = 0
    if(request.method == "POST"):
        songGuess = request.form.get("song-guess").strip()
    if(songGuess):
        print(f"songGuess{songGuess}")
        print(f"currentSong:{currentSong}")
        print(f"song:{track_list[currentSong]['Track_name']}")
        correctAnswer = songGuess.lower() == track_list[currentSong]['Track_name'].lower()
        print(f"comp:{correctAnswer}")
        
        currentSong+=1
    # track_json = json.dumps(track_list)
    # print(track_json)
    # print(f"index:{currentSong}")

    return render_template("game.html",track=track_list[currentSong],correctAnswer = correctAnswer)

'''
@app.route("/")
def index():
    if request.method == "POST":
        user_input = request.form["user_input"]
    track_list = []
    track_list.append(api.get_track("Bubble", "Yorushika"))
    track_list.append(api.get_track("Beyond the clouds, only me downwind", "Yorushika"))
    track_list.append(api.get_track("Sunny", "Yorushika"))
    return render_template("index.html", track_list=track_list)
'''

@app.route("/login", methods=["GET", "POST"])
def login():
    global currentSong
    global correctAnswer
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
            correctAnswer = -1
            return redirect(url_for("game"))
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
