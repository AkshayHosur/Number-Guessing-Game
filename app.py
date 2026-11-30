import json
import os
import random
from pathlib import Path

from flask import Flask, jsonify, render_template, request, session

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-before-production")

FILE_NAME = Path(os.environ.get("LEADERBOARD_FILE", "leaderboard.json"))
LEVELS = {
    "Easy": 50,
    "Medium": 100,
    "Hard": 1000,
}


def load_leaderboard():
    """Load separate Easy, Medium and Hard score lists."""
    default = {"Easy": [], "Medium": [], "Hard": []}

    if FILE_NAME.exists():
        try:
            with FILE_NAME.open("r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                for level in default:
                    if isinstance(data.get(level), list):
                        # Ignore malformed score records.
                        default[level] = [
                            item for item in data[level]
                            if isinstance(item, dict)
                            and isinstance(item.get("name"), str)
                            and isinstance(item.get("attempts"), int)
                        ]
        except (json.JSONDecodeError, OSError):
            pass

    return default


def save_leaderboard(data):
    """Save the leaderboard to leaderboard.json."""
    temporary_file = FILE_NAME.with_suffix(".tmp")
    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)
    temporary_file.replace(FILE_NAME)


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/api/start")
def start_game():
    body = request.get_json(silent=True) or {}
    name = str(body.get("name", "")).strip()[:20]
    level = body.get("level")

    if not name:
        return jsonify(error="Name cannot be empty!"), 400
    if level not in LEVELS:
        return jsonify(error="Please choose a valid difficulty level."), 400

    maximum = LEVELS[level]
    session["game"] = {
        "name": name,
        "level": level,
        "maximum": maximum,
        "secret_number": random.randint(1, maximum),
        "attempts": 0,
        "game_over": False,
    }

    return jsonify(level=level, maximum=maximum)


@app.post("/api/guess")
def make_guess():
    game = session.get("game")

    if not game or game.get("game_over"):
        return jsonify(error="Please start a new game first."), 400

    body = request.get_json(silent=True) or {}
    guess = body.get("guess")

    # bool is a subclass of int in Python, so reject it explicitly.
    if isinstance(guess, bool) or not isinstance(guess, int):
        return jsonify(error="Invalid input! Enter a whole number."), 400

    maximum = game["maximum"]
    if guess < 1 or guess > maximum:
        return jsonify(error=f"Please enter a number between 1 and {maximum}."), 400

    game["attempts"] += 1
    session["game"] = game

    if guess < game["secret_number"]:
        return jsonify(status="low", attempts=game["attempts"])
    if guess > game["secret_number"]:
        return jsonify(status="high", attempts=game["attempts"])

    game["game_over"] = True
    session["game"] = game

    data = load_leaderboard()
    data[game["level"]].append({
        "name": game["name"],
        "attempts": game["attempts"],
    })
    data[game["level"]].sort(key=lambda player: player["attempts"])
    data[game["level"]] = data[game["level"]][:10]
    save_leaderboard(data)

    return jsonify(
        status="won",
        name=game["name"],
        attempts=game["attempts"],
    )


@app.get("/api/leaderboard")
def leaderboard():
    data = load_leaderboard()
    for level in data:
        data[level].sort(key=lambda player: player["attempts"])
        data[level] = data[level][:10]
    return jsonify(data)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=False)
