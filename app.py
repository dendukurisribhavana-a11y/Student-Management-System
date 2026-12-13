from flask import Flask, render_template, request, redirect
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("students.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            email TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = get_db()
    students = conn.execute(
        "SELECT * FROM students"
    ).fetchall()
    conn.close()

    return render_template("index.html", students=students)

@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"].strip()
    roll_no = request.form["roll_no"].strip()
    department = request.form["department"].strip()
    email = request.form["email"].strip()

    if name and roll_no and department and email:
        conn = get_db()
        try:
            conn.execute("""
                INSERT INTO students
                (name, roll_no, department, email)
                VALUES (?, ?, ?, ?)
            """, (name, roll_no, department, email))
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        finally:
            conn.close()

    return redirect("/")

@app.route("/delete/<int:student_id>")
def delete_student(student_id):
    conn = get_db()
    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db()

    if request.method == "POST":
        name = request.form["name"].strip()
        roll_no = request.form["roll_no"].strip()
        department = request.form["department"].strip()
        email = request.form["email"].strip()

        if name and roll_no and department and email:
            try:
                conn.execute("""
                    UPDATE students
                    SET name=?, roll_no=?, department=?, email=?
                    WHERE id=?
                """, (name, roll_no, department, email, student_id))
                conn.commit()
            except sqlite3.IntegrityError:
                pass

        conn.close()
        return redirect("/")

    student = conn.execute(
        "SELECT * FROM students WHERE id=?",
        (student_id,)
    ).fetchone()

    conn.close()
    return render_template("edit.html", student=student)

if __name__ == "__main__":
    create_table()
    app.run(debug=True)