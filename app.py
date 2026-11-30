"""PulseAttend Flask application."""
from datetime import date
from flask import Flask, jsonify, render_template, request
from database.db import close_db, get_db, init_db

app = Flask(__name__)
app.config["JSON_SORT_KEYS"] = False
app.teardown_appcontext(close_db)

@app.before_request
def ensure_database():
    init_db()

@app.get("/")
def dashboard():
    return render_template("index.html")

@app.get("/api/health")
def health():
    return jsonify(status="ok", application="PulseAttend")

@app.route("/api/students", methods=["GET", "POST"])
def students():
    db = get_db()
    if request.method == "GET":
        rows = db.execute(
            """SELECT s.id, s.name, s.roll_number, s.email, s.created_at,
                      COUNT(a.id) AS attendance_days
               FROM students s LEFT JOIN attendance a ON a.student_id=s.id
               GROUP BY s.id ORDER BY s.name COLLATE NOCASE"""
        ).fetchall()
        return jsonify([dict(row) for row in rows])

    payload = request.get_json(silent=True) or request.form
    name = str(payload.get("name", "")).strip()
    roll = str(payload.get("roll_number", "")).strip()
    email = str(payload.get("email", "")).strip()
    if not name or not roll:
        return jsonify(error="Name and roll number are required."), 400
    try:
        cur = db.execute(
            "INSERT INTO students (name, roll_number, email) VALUES (?, ?, ?)",
            (name, roll, email or None),
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        if "UNIQUE constraint failed" in str(exc):
            return jsonify(error="A student with this roll number already exists."), 409
        app.logger.exception("Could not register student")
        return jsonify(error="Could not register student."), 500
    row = db.execute("SELECT * FROM students WHERE id=?", (cur.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201

@app.route("/api/attendance", methods=["GET", "POST"])
def attendance():
    db = get_db()
    if request.method == "GET":
        day = request.args.get("date", date.today().isoformat())
        rows = db.execute(
            """SELECT a.id, a.attendance_date, a.marked_at, a.status,
                      s.id AS student_id, s.name, s.roll_number
               FROM attendance a JOIN students s ON s.id=a.student_id
               WHERE a.attendance_date=? ORDER BY s.name COLLATE NOCASE""",
            (day,),
        ).fetchall()
        return jsonify([dict(row) for row in rows])

    payload = request.get_json(silent=True) or request.form
    roll = str(payload.get("roll_number", "")).strip()
    status = str(payload.get("status", "present")).strip().lower()
    day = str(payload.get("date", date.today().isoformat())).strip()
    if not roll:
        return jsonify(error="Roll number is required."), 400
    if status not in ("present", "absent", "late"):
        return jsonify(error="Status must be present, absent, or late."), 400
    try:
        date.fromisoformat(day)
    except ValueError:
        return jsonify(error="Date must use YYYY-MM-DD format."), 400
    student = db.execute("SELECT id FROM students WHERE roll_number=?", (roll,)).fetchone()
    if not student:
        return jsonify(error="Student not found. Register the student first."), 404
    try:
        db.execute(
            """INSERT INTO attendance (student_id, attendance_date, status)
               VALUES (?, ?, ?)""",
            (student["id"], day, status),
        )
        db.commit()
    except Exception as exc:
        db.rollback()
        if "UNIQUE constraint failed" in str(exc):
            return jsonify(error="Attendance has already been recorded for this student on this date."), 409
        app.logger.exception("Could not mark attendance")
        return jsonify(error="Could not mark attendance."), 500
    record = db.execute(
        """SELECT a.id, a.attendance_date, a.marked_at, a.status,
                  s.id AS student_id, s.name, s.roll_number
           FROM attendance a JOIN students s ON s.id=a.student_id
           WHERE a.student_id=? AND a.attendance_date=?""",
        (student["id"], day),
    ).fetchone()
    return jsonify(dict(record)), 201

@app.get("/api/dashboard-stats")
def dashboard_stats():
    db = get_db()
    today = date.today().isoformat()
    total = db.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    marked = db.execute(
        "SELECT COUNT(*) FROM attendance WHERE attendance_date=?", (today,)
    ).fetchone()[0]
    present = db.execute(
        "SELECT COUNT(*) FROM attendance WHERE attendance_date=? AND status='present'",
        (today,),
    ).fetchone()[0]
    late = db.execute(
        "SELECT COUNT(*) FROM attendance WHERE attendance_date=? AND status='late'",
        (today,),
    ).fetchone()[0]
    return jsonify(
        date=today, total_students=total, marked_today=marked,
        present_today=present, late_today=late,
        attendance_rate=round((present / total) * 100, 1) if total else 0,
    )

@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return jsonify(error="Endpoint not found."), 404
    return "Page not found", 404

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
