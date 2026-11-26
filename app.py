import json, os
from datetime import date
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
#secret key things
app.secret_key = os.environ.get("SECRET_KEY", "dev-fallback-key-change-me")

def loadUsers():
    with open("users.json", "r", encoding="utf-8") as file:
        return json.load(file)

def loadSongs():
    with open("songs.json", "r", encoding="utf-8") as file:
        return json.load(file)

def saveUserSong(username: str, songName: str, artist: str):
    #load existing data if the file exists
    if os.path.exists("songs.json"):
        with open("songs.json", "r", encoding="utf-8") as f:
            try:
                data = json.load(f)
            except json.JSONDecodeError:
                data = {}
    else:
        data = {}
    #attach song and artist username under today's date
    data.setdefault(str(date.today()), {}).setdefault(username, []).append({
        "songName": songName,
        "artist": artist,
    })
    #write changes to songs.json
    with open("songs.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)


#loads main page where all songs will be stored
@app.route("/")
def index():
    #load songs.json

    with open("songs.json", "r") as f:
        songData = json.load(f)
        #get items from today's date
        items = songData.get(str(date.today()), [])

    return render_template("index.html", items=items)

#loads login page
@app.route("/login", methods=(["GET", "POST"]))
def login():
    if request.method == "POST":
        #get input and assign variables
        username = request.form.get("username")
        password = request.form.get("password")

        users = loadUsers()

        #check if username exists and password matches, set session cookie
        if username in users and users[username]== password:
            session["username"] = username
            print(username)
            #checks if the user has already submitted a song today
            songsData = loadSongs()
            if username not in songsData.get(str(date.today()), []):
                return redirect(url_for("enterSong"))

    return render_template("login.html", error="Invalid username or password")

#loads song submission page
@app.route("/enterSong", methods=(["GET", "POST"]))
def enterSong():
    songsData = loadSongs()
    if "username" not in session or session["username"] in songsData.get(str(date.today()), []):
        return redirect(url_for("login"))

    if request.method == "POST":
        #assign song and artist to variables
        songName = request.form.get("songName")
        artist = request.form.get("artist")

        #save song and artist to songs.json
        saveUserSong(session["username"], str(songName), str(artist))


        return redirect(url_for("index"))

    return render_template("enterSong.html")

if __name__ == "__main__":
    app.run(debug=True)
