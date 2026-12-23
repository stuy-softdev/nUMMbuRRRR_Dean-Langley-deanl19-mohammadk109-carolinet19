<div>
    <h1 align="center">彌子瑕</h1>
    <div class="nUMMbuRRR1E" style="color:gold; font-size:large; text-shadow: 0 0 10px #fff, 0 0 20px #fff, 0 0 30px gold, 0 0 40px yellow, 0 0 50px orange, 0 0 60px orange, 0 0 70px orange;" align="center">
        Team nUMMbuRRR1E
    </div>
    <p align="center">
        <br/>
        <i>Dean, Ehan, Caroline</i>
    <p>
</div>

## The team:

<div class="the_team" align="center">
  <table>
    <!-- Dean -->
    <tr>
      <td width="400" align="right">
        <h3>Dean Micheal Langley</h3>
        <p><strong>Role:</strong></p>
        <p><i>
            Project Manager!!!<br/>
            Also js whiz
        </i></p>
        <p>Side kick: Emmie</p>
        <p>
          <a href="https://github.com/dire-axolotl">GitHub</a>
        </p>
      </td>
      <td width="220" align="center">
        <img src="imgs/Dean-Langley_Emmie.png" alt="Dean Micheal Langley" />
      </td>
    </tr>
    <!-- Ehan (me) -->
    <tr>
      <td width="220" align="center">
        <img src="imgs/Mohammad-Ehan-Khan_Phi.jpg" alt="Mohammad Ehan Khan" />
      </td>
      <td width="400" align="left">
        <h3>Mohammad (Ehan) Khan</h3>
        <p><strong>Role:</strong></p>
        <p><i>
            API & Back-end guy<br/>
            CSS nerd
        </i></p>
        <p>Side kick: Phi</p>
        <p>
          <a href="https://github.com/eHan-2557">GitHub</a>
        </p>
      </td>
    </tr>
    <!-- Caroline -->
    <tr>
      <td width="400" align="left">
        <h3>Caroline Tham</h3>
        <p><strong>Role:</strong></p>
        <p><i>
            Database warden<br/>
            Back-up back-end wizard
        </i></p>
        <p>Side kick: Red</p>
        <p>
          <a href=https://github.com/ctham13>GitHub</a>
        </p>
      </td>
      <td width="220" align="center">
        <img src="imgs/Caroline-Tham_Red.jpg" alt="Caroline Tham" />
      </td>
    </tr>
  </table>
</div>

## 彌子瑕(mizixia)
Music discovery and trivia games are often locked behind paid subscriptions, complex accounts, or rigid playlists that do not let groups play together casually. For music fans, musicians, or group leaders running an ice-breaker, there is no lightweight web app that combines short audio clips, lyrics, and a customizable song library into a quick guessing game.

Our app solves this by pairing Deezer (song clips and artist artwork), LRCLIB (lyrics), and Jamendo (background music) inside a Flask and SQLite web app. Players can create an account, add songs to a personal playlist by entering a title and artist, then hear a random clip and submit a guess. The game shows whether the answer is correct, while the app stores each user's songs and lyrics for later rounds.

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
