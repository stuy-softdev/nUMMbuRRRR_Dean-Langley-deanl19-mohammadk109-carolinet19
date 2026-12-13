'''
nUMMbuRRRR
Main Ownership: 67diddyblud
Description: handles flask and jinja coordination, along with
Time spent: 5h
'''

import os

from flask import Flask
from flask import redirect
from flask import render_template
from flask import request
from flask import session
from flask import url_for

import functions
import build_db

app = Flask(__name__)
app.secret_key = os.urandom(32)


@app.route("/")
def index():
    return render_template("index.html")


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


@app.route("/story")
@app.route("/home")
def home():
    if "user_id" not in session:
        return redirect(url_for("login"))
    #split stories into ones this user has written in and ones they can stilla dd to
    user_id = session["user_id"]
    return render_template("home.html",
                           greeting_message="Hi " + session["username"],
                           your_stories=functions.stories(user_id),
                           other_stories=functions.available_stories(user_id))


@app.route("/story/new", methods=["GET", "POST"])
def storyNew():
    if "user_id" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form.get("story-name", "")
        text = request.form.get("story", "")

        if not title.strip() or not text.strip():
            return render_template("create_story.html", error="Enter a title and an opening passage.", title=title, text=text)

        #opening passage = creator's one turn
        functions.create_story(session["user_id"], title.strip(), text.strip())
        return redirect(url_for("home"))
        
    return render_template("create_story.html")


@app.route("/story/<int:story_id>")
def storyId(story_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    story = functions.get_story(story_id)

    if story is None:
        return redirect(url_for("home"))
    
    #direct link opens full story after reader has contributed
    if not functions.has_contributed(session["user_id"], story_id):
        return redirect(url_for("storyContribute", story_id=story_id))
    
    return render_template("view_story.html", story_name=story["title"],
                           passages=functions.full_story(story_id))


@app.route("/story/<int:story_id>/contribute", methods=["GET", "POST"])
def storyContribute(story_id):
    if "user_id" not in session:
        return redirect(url_for("login"))

    story = functions.get_story(story_id)
    if story is None:
        return redirect(url_for("home"))
    
    user_id = session["user_id"]
    #check again in case user submits old form after contributed
    if functions.has_contributed(user_id, story_id):
        return redirect(url_for("storyId", story_id=story_id))

    if request.method == "POST":
        text = request.form.get("story", "")

        #checks if stry input box is empty
        if not text.strip():
            return render_template("contribute_story.html", story_name=story["title"],
                                   story_text=functions.latest_passage(story_id),
                                   error="Enter a passage before submitting.", text=text)

        functions.add_contribution(user_id, story_id, text.strip())
        return redirect(url_for("storyId", story_id=story_id))
    #give next writer only latest passage to work from
    return render_template("contribute_story.html", story_name=story["title"], story_text=functions.latest_passage(story_id))


if __name__ == "__main__":
    build_db.build_db()
    app.run()
