from __future__ import annotations

import json
import random
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock

from flask import Flask, jsonify, render_template, request

ROOT = Path(__file__).resolve().parent
DATA_FILE = ROOT / "data" / "scenarios.json"
app = Flask(__name__)
posts_lock = Lock()


def load_data() -> dict:
    with DATA_FILE.open(encoding="utf-8") as file:
        return json.load(file)


def save_posts(posts: list[dict]) -> None:
    with posts_lock:
        data = load_data()
        data["posts"] = posts
        temporary = DATA_FILE.with_suffix(".tmp")
        temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(DATA_FILE)


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/scenarios")
def scenarios():
    return jsonify(load_data())


@app.post("/api/evaluate")
def evaluate():
    payload = request.get_json(silent=True) or {}
    phrase = str(payload.get("phrase", "")).strip()
    dialect = payload.get("dialect", "四縣腔")
    if dialect not in ("四縣腔", "海陸腔"):
        return jsonify({"error": "請選擇有效腔調。"}), 400
    if not phrase:
        return jsonify({"error": "先選一句客語來練習吧。"}), 400
    feedback = [
        "有開口就很棒了！慢慢說，熟悉感會一點一點累積。",
        "這句說得很有心意。腔調不用急著完美，今天比昨天多一點點就好。",
        "練習完成！試著再聽一次，找到自己喜歡的節奏。",
    ]
    return jsonify({"message": random.choice(feedback), "phrase": phrase, "dialect": dialect, "score": random.randint(82, 98)})


@app.route("/api/posts", methods=["GET", "POST"])
def posts():
    if request.method == "GET":
        return jsonify(load_data().get("posts", []))
    payload = request.get_json(silent=True) or {}
    message = str(payload.get("message", "")).strip()
    task_done = bool(payload.get("task_done", False))
    if not message:
        return jsonify({"error": "寫下一句今天的小心得吧。"}), 400
    if len(message) > 160:
        return jsonify({"error": "心得請控制在 160 字以內。"}), 400
    with posts_lock:
        current = load_data().get("posts", [])
        post = {
            "id": f"p-{int(datetime.now(timezone.utc).timestamp() * 1000)}-{random.randint(100,999)}",
            "author": "匿名客語練習生",
            "message": message,
            "task_done": task_done,
            "likes": 0,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        current.insert(0, post)
        data = load_data()
        data["posts"] = current[:100]
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return jsonify(post), 201


@app.post("/api/posts/<post_id>/like")
def like_post(post_id: str):
    with posts_lock:
        data = load_data()
        post = next((item for item in data.get("posts", []) if item.get("id") == post_id), None)
        if post is None:
            return jsonify({"error": "找不到這則打卡。"}), 404
        post["likes"] = int(post.get("likes", 0)) + 1
        DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return jsonify({"id": post_id, "likes": post["likes"]})


if __name__ == "__main__":
    app.run(debug=True)
