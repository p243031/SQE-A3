from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from pathlib import Path

app = Flask(__name__)
app.secret_key = "change-this-development-secret"
DB_PATH = Path(__file__).with_name("students.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reg_no TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            department TEXT NOT NULL
        )""")

def logged_in():
    return "user_id" in session

@app.route("/")
def home():
    if not logged_in():
        return redirect(url_for("login"))
    return redirect(url_for("students_page"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 4:
            flash("Username must be at least 3 characters and password at least 4.")
            return render_template("register.html")
        try:
            with get_db() as db:
                cur = db.execute("INSERT INTO users(username, password_hash) VALUES (?, ?)",
                                 (username, generate_password_hash(password)))
                session["user_id"] = cur.lastrowid
                session["username"] = username
            return redirect(url_for("students_page"))
        except sqlite3.IntegrityError:
            flash("Username already exists.")
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        with get_db() as db:
            user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        if user and check_password_hash(user["password_hash"], password):
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            return redirect(url_for("students_page"))
        flash("Invalid username or password.")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/students")
def students_page():
    if not logged_in():
        return redirect(url_for("login"))
    q = request.args.get("q", "").strip()
    with get_db() as db:
        if q:
            rows = db.execute("""SELECT * FROM students
                WHERE name LIKE ? OR reg_no LIKE ? ORDER BY id DESC""",
                (f"%{q}%", f"%{q}%")).fetchall()
        else:
            rows = db.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return render_template("students.html", students=rows, q=q)

@app.route("/students/add", methods=["POST"])
def add_student():
    if not logged_in():
        return redirect(url_for("login"))
    data = [request.form.get(k, "").strip() for k in ("reg_no", "name", "email", "department")]
    if not all(data):
        flash("All student fields are required.")
        return redirect(url_for("students_page"))
    try:
        with get_db() as db:
            db.execute("INSERT INTO students(reg_no, name, email, department) VALUES (?, ?, ?, ?)", data)
        flash("Student added successfully.")
    except sqlite3.IntegrityError:
        flash("Registration number already exists.")
    return redirect(url_for("students_page"))

@app.route("/students/<int:student_id>/update", methods=["POST"])
def update_student(student_id):
    if not logged_in():
        return redirect(url_for("login"))
    data = [request.form.get(k, "").strip() for k in ("reg_no", "name", "email", "department")]
    if not all(data):
        flash("All student fields are required.")
    else:
        try:
            with get_db() as db:
                cur = db.execute("""UPDATE students SET reg_no=?, name=?, email=?, department=?
                    WHERE id=?""", (*data, student_id))
            flash("Student updated." if cur.rowcount else "Student not found.")
        except sqlite3.IntegrityError:
            flash("Registration number already exists.")
    return redirect(url_for("students_page"))

@app.route("/students/<int:student_id>/delete", methods=["POST"])
def delete_student(student_id):
    if not logged_in():
        return redirect(url_for("login"))
    with get_db() as db:
        cur = db.execute("DELETE FROM students WHERE id=?", (student_id,))
    flash("Student deleted." if cur.rowcount else "Student not found.")
    return redirect(url_for("students_page"))

# REST API endpoints used by Postman and JMeter
@app.route("/api/students", methods=["GET"])
def api_get_students():
    with get_db() as db:
        rows = db.execute("SELECT * FROM students ORDER BY id").fetchall()
    return jsonify([dict(row) for row in rows]), 200

@app.route("/api/students/<int:student_id>", methods=["GET"])
def api_get_student(student_id):
    with get_db() as db:
        row = db.execute("SELECT * FROM students WHERE id=?", (student_id,)).fetchone()
    if not row:
        return jsonify({"error": "Student not found"}), 404
    return jsonify(dict(row)), 200

@app.route("/api/students", methods=["POST"])
def api_add_student():
    data = request.get_json(silent=True) or {}
    required = ("reg_no", "name", "email", "department")
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify({"error": "All fields are required"}), 400
    try:
        with get_db() as db:
            cur = db.execute("""INSERT INTO students(reg_no, name, email, department)
                VALUES (?, ?, ?, ?)""", tuple(data[k].strip() for k in required))
        return jsonify({"message": "Student created", "id": cur.lastrowid}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Registration number already exists"}), 409

@app.route("/api/students/<int:student_id>", methods=["PUT"])
def api_update_student(student_id):
    data = request.get_json(silent=True) or {}
    required = ("reg_no", "name", "email", "department")
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify({"error": "All fields are required"}), 400
    try:
        with get_db() as db:
            cur = db.execute("""UPDATE students SET reg_no=?, name=?, email=?, department=?
                WHERE id=?""", (*[data[k].strip() for k in required], student_id))
        if not cur.rowcount:
            return jsonify({"error": "Student not found"}), 404
        return jsonify({"message": "Student updated"}), 200
    except sqlite3.IntegrityError:
        return jsonify({"error": "Registration number already exists"}), 409

@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def api_delete_student(student_id):
    with get_db() as db:
        cur = db.execute("DELETE FROM students WHERE id=?", (student_id,))
    if not cur.rowcount:
        return jsonify({"error": "Student not found"}), 404
    return jsonify({"message": "Student deleted"}), 200

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
