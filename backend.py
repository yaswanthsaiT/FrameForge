import json
import platform
import subprocess
import psutil

from flask import (
    Flask,
    render_template,
    jsonify,
    request
)

app = Flask(__name__)

# -------------------------
# Home Page
# -------------------------

@app.route("/")
def home():
    return render_template("index.html")


# -------------------------
# System Information API
# -------------------------

@app.route("/api/system")
def system():

    cpu = subprocess.getoutput(
        "lscpu | grep 'Model name'"
    )

    gpu = subprocess.getoutput(
        "lspci | grep -i vga"
    )

    ram_gb = round(
        psutil.virtual_memory().total / (1024**3),
        1
    )

    disk_gb = round(
        psutil.disk_usage("/").total / (1024**3),
        1
    )

    return jsonify({
        "cpu": cpu,
        "gpu": gpu,
        "ram": f"{ram_gb} GB",
        "storage": f"{disk_gb} GB",
        "os": platform.platform(),
        "score": "B"
    })


# -------------------------
# Game Analyzer API
# -------------------------

@app.route("/api/analyze")
def analyze():

    game_name = request.args.get(
        "game",
        ""
    ).lower().strip()

    try:

        with open(
            "games.json",
            "r"
        ) as f:

            games = json.load(f)

    except Exception as e:

        return jsonify({
            "status": "Error",
            "message": str(e)
        })

    if game_name not in games:

        return jsonify({
            "status": "Game Not Found",
            "message":
            "This game is not in the FrameForge database."
        })

    game = games[game_name]

    ram_gb = round(
        psutil.virtual_memory().total / (1024**3),
        1
    )

    # ------------------------------------------------
    # Temporary scoring system
    # ------------------------------------------------

    cpu_output = subprocess.getoutput(
        "lscpu | grep 'Model name'"
    ).lower()

    gpu_output = subprocess.getoutput(
        "lspci | grep -i vga"
    ).lower()

    user_cpu_score = 5
    user_gpu_score = 3

    if "i7" in cpu_output:
        user_cpu_score = 7

    if "intel hd 620" in gpu_output:
        user_gpu_score = 3

    cpu_pass = (
        user_cpu_score >= game["cpu_score"]
    )

    gpu_pass = (
        user_gpu_score >= game["gpu_score"]
    )

    ram_pass = (
        ram_gb >= game["ram"]
    )

    if cpu_pass and gpu_pass and ram_pass:

        status = "Playable"

    elif cpu_pass and ram_pass:

        status = "Limited"

    else:

        status = "Not Recommended"

    bottleneck = "GPU"

    if not ram_pass:
        bottleneck = "RAM"

    if not cpu_pass:
        bottleneck = "CPU"

    if status == "Playable":

        explanation = (
            "Your hardware meets or exceeds "
            "the recommended requirements."
        )

    elif status == "Limited":

        explanation = (
            "The game should run but "
            "performance may be limited."
        )

    else:

        explanation = (
            "One or more components are "
            "below the recommended requirements."
        )

    return jsonify({

        "game": game_name,

        "status": status,

        "cpu_pass": cpu_pass,

        "gpu_pass": gpu_pass,

        "ram_pass": ram_pass,

        "bottleneck": bottleneck,

        "explanation": explanation,

        "requirements": {

            "ram": game["ram"],

            "cpu_score": game["cpu_score"],

            "gpu_score": game["gpu_score"]

        }

    })


# -------------------------
# Launch Server
# -------------------------

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
