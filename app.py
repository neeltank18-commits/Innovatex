import os, json
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from werkzeug.utils import secure_filename
from time import time

app = Flask(__name__)
CORS(app)

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data")
RESUME_DIR = os.path.join(BASE, "resumes")
VIDEO_DIR = os.path.join(BASE, "videos")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(RESUME_DIR, exist_ok=True)
os.makedirs(VIDEO_DIR, exist_ok=True)

DATA_FILE = os.path.join(DATA_DIR, "candidates.json")

def load():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE) as f:
        return json.load(f)

def save(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

# -------- RESUME --------
@app.route("/upload-resume", methods=["POST"])
def upload_resume():
    data = load()

    file = request.files["resume"]
    filename = secure_filename(file.filename)
    file.save(os.path.join(RESUME_DIR, filename))

    candidate = {
        "id": int(time() * 1000),   # ✅ stable unique ID
        "name": request.form["name"],
        "position": request.form["position"],
        "resume": filename,
        "video": None,
        "structured": None,
        "status": "PENDING"
    }

    data.append(candidate)
    save(data)
    return jsonify({"msg": "Resume uploaded"})

# -------- STRUCTURED --------
@app.route("/submit-structured", methods=["POST"])
def submit_structured():
    body = request.json
    cid = body["id"]

    candidates = load()

    for c in candidates:
        if c["id"] == cid:
            c["structured"] = {
                "q1": body.get("q1", ""),
                "q2": body.get("q2", ""),
                "q3": body.get("q3", "")
            }
            break

    save(candidates)
    return jsonify({"msg": "Structured saved"})

# -------- VIDEO --------
@app.route("/upload-video", methods=["POST"])
def upload_video():
    cid = int(request.form["id"])
    video = request.files["video"]

    filename = secure_filename(f"video_{cid}_{int(time())}.webm")
    video.save(os.path.join(VIDEO_DIR, filename))

    data = load()
    for c in data:
        if c["id"] == cid:
            c["video"] = filename
            break

    save(data)
    return jsonify({"msg": "Video uploaded"})

# -------- STATUS UPDATE (🔥 THIS WAS MISSING 🔥) --------
@app.route("/update-status", methods=["POST"])
def update_status():
    body = request.json
    cid = body["id"]
    status = body["status"]

    data = load()
    for c in data:
        if c["id"] == cid:
            c["status"] = status
            break

    save(data)
    return jsonify({"msg": "Status updated"})

# -------- FILE SERVING --------
@app.route("/resumes/<path:filename>")
def serve_resume(filename):
    return send_from_directory(RESUME_DIR, filename)

@app.route("/videos/<path:filename>")
def serve_video(filename):
    return send_from_directory(VIDEO_DIR, filename)

# -------- FETCH --------
@app.route("/candidates")
def candidates():
    return jsonify(load())

if __name__ == "__main__":
    app.run(debug=True)