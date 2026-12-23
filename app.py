from flask import (
    Flask,
    render_template,
    jsonify,
    request,
    redirect,
    url_for,
    abort,
    session
)

from werkzeug.security import check_password_hash
from flask_wtf.csrf import CSRFProtect
from functools import wraps
from pathlib import Path

import sqlite3
import os
from dotenv import load_dotenv

load_dotenv()


# Flask configuration

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

ADMIN_PASSWORD_HASH = os.environ["ADMIN_PASSWORD_HASH"]

csrf = CSRFProtect(app)

DB_PATH = Path(__file__).resolve().parent / "letters.db"


# Database connection

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Initialise database

def init_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS letters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    conn.commit()
    conn.close()


# Authentication decorator

def login_required(function):

    @wraps(function)
    def wrapper(*args, **kwargs):

        if not session.get("admin_logged_in"):
            return redirect(url_for("login"))

        return function(*args, **kwargs)

    return wrapper


# Homepage

@app.route("/")
def home():

    conn = get_db()

    letters = conn.execute(
        "SELECT * FROM letters ORDER BY id"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        letters=letters
    )


# Letter API

@app.route("/api/letters/<int:letter_id>")
def get_letter(letter_id):

    conn = get_db()

    letter = conn.execute(
        "SELECT * FROM letters WHERE id = ?",
        (letter_id,)
    ).fetchone()

    conn.close()

    if letter is None:
        return jsonify({"error": "Letter not found"}), 404

    return jsonify(dict(letter))


# Admin login

@app.route("/login", methods=["GET", "POST"])
def login():

    error = None

    if request.method == "POST":

        password = request.form.get("password", "")

        if check_password_hash(
            ADMIN_PASSWORD_HASH,
            password
        ):

            session.clear()
            session["admin_logged_in"] = True

            return redirect(url_for("admin"))

        error = "Incorrect password."

    return render_template(
        "login.html",
        error=error
    )


# Admin logout

@app.route("/logout", methods=["POST"])
@login_required
def logout():

    session.clear()

    return redirect(url_for("login"))


# Admin dashboard

@app.route("/admin")
@login_required
def admin():

    conn = get_db()

    letters = conn.execute(
        "SELECT * FROM letters ORDER BY id"
    ).fetchall()

    conn.close()

    return render_template(
        "admin.html",
        letters=letters
    )


# Add letter

@app.route("/admin/add", methods=["POST"])
@login_required
def add_letter():

    label = request.form["label"].strip()
    message = request.form["message"].strip()

    if not label or not message:
        abort(400)

    conn = get_db()

    conn.execute(
        "INSERT INTO letters (label, message) VALUES (?, ?)",
        (label, message)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# Edit letter

@app.route("/admin/edit/<int:letter_id>",
           methods=["GET", "POST"])
@login_required
def edit_letter(letter_id):

    conn = get_db()

    letter = conn.execute(
        "SELECT * FROM letters WHERE id = ?",
        (letter_id,)
    ).fetchone()

    if letter is None:
        conn.close()
        abort(404)

    if request.method == "POST":

        label = request.form["label"].strip()
        message = request.form["message"].strip()

        if not label or not message:
            conn.close()
            abort(400)

        conn.execute(
            """
            UPDATE letters
            SET label = ?, message = ?
            WHERE id = ?
            """,
            (label, message, letter_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for("admin"))

    conn.close()

    return render_template(
        "edit.html",
        letter=letter
    )


# Delete letter

@app.route("/admin/delete/<int:letter_id>",
           methods=["POST"])
@login_required
def delete_letter(letter_id):

    conn = get_db()

    conn.execute(
        "DELETE FROM letters WHERE id = ?",
        (letter_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))


# Run application

if __name__ == "__main__":
    init_db()
    app.run(debug=False)