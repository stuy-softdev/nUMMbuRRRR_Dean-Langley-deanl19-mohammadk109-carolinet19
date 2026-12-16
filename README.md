<div>
    <h1 align="center">[proj name]</h1>
    <div class="nUMMbuRRR1E" style="color:gold; font-size:large; text-shadow: 0 0 10px #fff, 0 0 20px #fff, 0 0 30px gold, 0 0 40px yellow, 0 0 50px orange, 0 0 60px orange, 0 0 70px orange;" align="center">
        Team nUMMbuRRR1E
    </div>
    <p align="center">
        <br/>
        <i>Dean, Ehan, Caroline, Bryan</i>
    <p>
</div>

## The team:

## 彌子瑕(mizixia)
Music discovery and trivia games are often locked behind paid subscriptions, complex accounts, or rigid playlists that do not let groups play together casually. For music fans, musicians, or group leaders running an ice-breaker, there is no lightweight web app that combines short audio clips, lyrics, and artist background into a quick guessing loop while tracking personal progress over time.

Our app solves this by pairing Deezer (song clips, titles, and artist photos), LRCLIB (lyrics), and MusicBrainz (artist country info) inside a Flask and SQLite web app. Players can hear a clip, submit a guess (with forgiving text normalization handled server-side), learn details about the artist afterward, and—when logged in via Flask sessions—view past rounds and scores to track improvement.

## Install guide
### First, clone the repository and load the requirements into a python virtual environment
```bash
git clone git@github.com:stuy-softdev/nUMMbuRRR1_Dean-Langley-deanl19-mohammadk109-carolinet19-bryanl181.git number_p1
cd number_p1
```
MacOS / Linux:
```
python3 -m venv .venv
source .venv/bin/activate
```
Windows:
```
py -m venv .venv
.venv\Scripts\Activate.ps1
```
Install dependencies:
```bash
pip install -r requirements.txt
```
Now you can run the flask app

## Launch codes
### Launch the flask app
```bash
python3 app/serve.py
```
