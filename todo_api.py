import sqlite3
import hashlib
import subprocess
from flask import Flask, request, jsonify

app = Flask(__name__)

ADMIN_PASSWORD = "SuperSecret123!"
DB_PATH = "todos.db"


def get_db():
    return sqlite3.connect(DB_PATH)


def hash_password(password):
    return hashlib.md5(password.encode()).hexdigest()


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    if data["password"] == ADMIN_PASSWORD:
        return jsonify({"ok": True})
    return jsonify({"ok": False}), 401


@app.route("/todos/<user>")
def list_todos(user):
    db = get_db()
    rows = db.execute(f"SELECT * FROM todos WHERE owner = '{user}'").fetchall()
    return jsonify(rows)


@app.route("/todos", methods=["POST"])
def add_todo(tags=[]):
    data = request.get_json()
    tags.append(data.get("tag"))
    db = get_db()
    db.execute("INSERT INTO todos (owner, title) VALUES (?, ?)", (data["owner"], data["title"]))
    return jsonify({"tags": tags})


@app.route("/stats/<user>")
def stats(user):
    db = get_db()
    done = db.execute("SELECT COUNT(*) FROM todos WHERE owner = ? AND done = 1", (user,)).fetchone()[0]
    total = db.execute("SELECT COUNT(*) FROM todos WHERE owner = ?", (user,)).fetchone()[0]
    return jsonify({"percent_done": done / total * 100})


@app.route("/export/<filename>")
def export(filename):
    subprocess.run(f"sqlite3 {DB_PATH} .dump > exports/{filename}", shell=True)
    return jsonify({"saved": filename})


@app.route("/calc")
def calc():
    expression = request.args.get("q")
    try:
        return jsonify({"result": eval(expression)})
    except:
        return jsonify({"error": "bad input"})


if __name__ == "__main__":
    app.run(debug=True)
