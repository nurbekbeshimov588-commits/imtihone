import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, flash, g, redirect, render_template, request, url_for

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "tasks.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "dev-secret-key-change-me"


def get_db():
    if "db" not in g:
        conn = sqlite3.connect(DATABASE)
        conn.row_factory = sqlite3.Row
        g.db = conn
    return g.db


@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            due_date TEXT,
            is_done INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL
        )
        """
    )
    db.commit()


@app.before_request
def ensure_db():
    init_db()


@app.route("/")
def index():
    db = get_db()
    status = request.args.get("status", "all")
    query = "SELECT * FROM tasks"
    params = []
    if status == "active":
        query += " WHERE is_done = 0"
    elif status == "done":
        query += " WHERE is_done = 1"
    query += " ORDER BY is_done ASC, CASE WHEN due_date IS NULL OR due_date = '' THEN 1 ELSE 0 END, due_date ASC, created_at DESC"
    tasks = db.execute(query, params).fetchall()

    counts = db.execute(
        """
        SELECT
            COUNT(*) AS total,
            SUM(CASE WHEN is_done = 0 THEN 1 ELSE 0 END) AS active,
            SUM(CASE WHEN is_done = 1 THEN 1 ELSE 0 END) AS done
        FROM tasks
        """
    ).fetchone()
    return render_template("index.html", tasks=tasks, status=status, counts=counts)


def _clean(value):
    return (value or "").strip()


@app.route("/add", methods=["POST"])
def add_task():
    title = _clean(request.form.get("title"))
    description = _clean(request.form.get("description"))
    due_date = _clean(request.form.get("due_date"))

    if not title:
        flash("Vazifa nomi kiritilishi shart.", "error")
        return redirect(url_for("index"))

    db = get_db()
    db.execute(
        """
        INSERT INTO tasks (title, description, due_date, is_done, created_at)
        VALUES (?, ?, ?, 0, ?)
        """,
        (title, description or None, due_date or None, datetime.now().isoformat(timespec="seconds")),
    )
    db.commit()
    flash("Vazifa qo'shildi.", "success")
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    db = get_db()
    task = db.execute("SELECT id, is_done FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        flash("Vazifa topilmadi.", "error")
        return redirect(url_for("index"))
    db.execute("UPDATE tasks SET is_done = ? WHERE id = ?", (0 if task["is_done"] else 1, task_id))
    db.commit()
    return redirect(url_for("index", status=request.args.get("status", "all")))


@app.route("/edit/<int:task_id>", methods=["GET", "POST"])
def edit_task(task_id):
    db = get_db()
    task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    if task is None:
        flash("Vazifa topilmadi.", "error")
        return redirect(url_for("index"))

    if request.method == "POST":
        title = _clean(request.form.get("title"))
        description = _clean(request.form.get("description"))
        due_date = _clean(request.form.get("due_date"))
        if not title:
            flash("Vazifa nomi kiritilishi shart.", "error")
            return render_template("edit.html", task=task)
        db.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, due_date = ?
            WHERE id = ?
            """,
            (title, description or None, due_date or None, task_id),
        )
        db.commit()
        flash("Vazifa yangilandi.", "success")
        return redirect(url_for("index"))

    return render_template("edit.html", task=task)


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    db = get_db()
    db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    db.commit()
    flash("Vazifa o'chirildi.", "success")
    return redirect(url_for("index", status=request.args.get("status", "all")))


if __name__ == "__main__":
    # Ensure DB exists when running directly
    with app.app_context():
        init_db()
    app.run(debug=True)
