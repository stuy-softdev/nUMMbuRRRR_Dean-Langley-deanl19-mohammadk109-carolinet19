'''
nUMMbuRRRR
Main Ownership: 67diddyblud
Description: handles flask, js, and jinja coordination
Time spent: 5h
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

@app.route("/")
def index():
    # If user is logged in, show the welcome/logout page
    if "username" in session:
        return render_template('index.html')
    else:
        # Otherwise, show the landing page with the Login / Create account buttons
        return render_template('login.html')

<<<<<<< HEAD
# '''
# @app.route("/")
# def index():
#     if request.method == "POST":
#         user_input = request.form["user_input"]
#     track_list = []
#     track_list.append(api.get_track("Bubble", "Yorushika"))
#     track_list.append(api.get_track("Beyond the clouds, only me downwind", "Yorushika"))
#     track_list.append(api.get_track("Sunny", "Yorushika"))
#     return render_template("index.html", track_list=track_list)
# '''

# This function is going to be useful but we don't have functions.py so it doesn't work

@app.route("/login", methods=["GET", "POST"])
def login():
    # GET = they just want to see the page
    if request.method == "GET":
        return render_template('login.html')
    # Otherwise it's a POST: they submitted the form
    username = request.form.get('username')
    password = request.form.get('password')
    if(db.check_login(username, password) != None):
        session["username"] = username  # Establish session state
        return render_template("index.html")
    else:
        return render_template("login.html", error ="Incorrect username or password")

    create_username = request.form.get('create_username')
    create_password = request.form.get('create_password')
    confirm = request.form.get('confirm_password')
    # Checks if either field is empty
    if not username or not password:
        return render_template("login.html", error ="Username and password cannot be empty.")
    if password != confirm:
        return render_template("login.html", error ="Passwords do not match.")
    # Check if username already exists
    elif not db.add_user(username, password):
        return render_template("login.html", error="Username already exists! Try logging in.")
    return render_template("index.html")


# '''
# @app.route("/login", methods=["GET", "POST"])
# def login():
#     if request.method == "POST":
#         #spaces can be part of password but needs to be stripped from username
#         username = request.form.get("username", "").strip()
#         password = request.form.get("password", "")
=======
@app.route("/home")
def home():
    return render_template("home.html")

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
    if request.method == "POST":
        #spaces can be part of password but needs to be stripped from username
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
>>>>>>> main

#         if not username or not password:
#             return render_template("login.html", error="Enter your username and password.", username=username)

<<<<<<< HEAD
#         user_id = db.check_login(username, password)
#         if user_id is not None:
#             #clear old session before signing in as this user
#             session.clear()
#             session["user_id"] = user_id
#             session["username"] = username
#             return redirect(url_for("home"))
#         return render_template("login.html", error="Incorrect username or password.", username=username)
=======
        user_id = functions.check_login(username, password)
        if user_id is not None:
            #clear old session before signing in as this user
            session.clear()
            session["user_id"] = user_id
            session["username"] = username
            return redirect(url_for("home"))
        return render_template("login.html", error="Incorrect username or password.", username=username)
>>>>>>> main

#     return render_template("login.html")


# @app.route("/logout")
# def logout():
#     session.clear()
#     return redirect(url_for("index"))


# @app.route("/register", methods=["GET", "POST"])
# def register():
#     if request.method == "POST":
#         username = request.form.get("username", "").strip()
#         password = request.form.get("password", "")
#         confirm_password = request.form.get("confirm_password", "")

#         if not username or not password.strip() or not confirm_password:
#             return render_template("register.html", error="Fill in all fields.", username=username)

#         if password != confirm_password:
#             return render_template("register.html", error="Passwords do not match.", username=username)

<<<<<<< HEAD
#         if not db.user_registered(username, password):
#             return render_template("register.html", error="This username already exists.", username=username)
=======
        if not functions.user_registered(username, password):
            return render_template("register.html", error="This username already exists.", username=username)
>>>>>>> main

#         return redirect(url_for("login"))

#     return render_template("register.html")

# if __name__ == "__main__":
#     app.debug = True
#     app.run()
# '''