from flask import Flask, render_template, request, redirect, session
from functools import wraps
from database import get_db

app = Flask(__name__)
app.secret_key = "VERY_SECRET_KEY_123"  # обязательно для session


# --------------------------------------
# ДЕКОРАТОР ДОСТУПА
# --------------------------------------
def login_required(role=None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if "user_id" not in session:
                return redirect("/login")

            if role and session.get("role") != role:
                return "❌ У вас нет прав доступа."

            return func(*args, **kwargs)
        return wrapper
    return decorator


# --------------------------------------
# LOGIN PAGE
# --------------------------------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        user = conn.execute("""
            SELECT * FROM Users 
            WHERE Username = ? AND Password = ?
        """, (username, password)).fetchone()

        if user:
            session["user_id"] = user["UserID"]
            session["username"] = user["Username"]
            session["role"] = user["Role"]
            return redirect("/")

        return render_template("login.html", error="Неверный логин или пароль")

    return render_template("login.html")


# --------------------------------------
# LOGOUT
# --------------------------------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


# --------------------------------------
# ГЛАВНАЯ
# --------------------------------------
@app.route("/")
@login_required()
def index():
    return render_template("index.html")


# --------------------------------------
# СТУДЕНТЫ
# --------------------------------------
@app.route("/students")
@login_required()
def students():
    conn = get_db()
    students = conn.execute("""
        SELECT S.StudentID, S.FullName, S.BirthDate, S.Nationality, G.GroupName
        FROM Students S
        JOIN Groups G ON S.GroupID = G.GroupID
        ORDER BY G.GroupName, S.FullName
    """).fetchall()
    conn.close()
    return render_template("students.html", students=students)


# ДОБАВИТЬ СТУДЕНТА
@app.route("/students/add", methods=["GET", "POST"])
@login_required(role="admin")
def add_student():
    conn = get_db()
    groups = conn.execute("SELECT * FROM Groups ORDER BY GroupName").fetchall()

    if request.method == "POST":
        conn.execute("""
            INSERT INTO Students (FullName, BirthDate, Nationality, GroupID, EnrollmentYear)
            VALUES (?, ?, ?, ?, ?)
        """, (request.form["fullname"],
              request.form["birthdate"],
              request.form["nationality"],
              request.form["group_id"],
              request.form["enrollment_year"]))
        conn.commit()
        conn.close()
        return redirect("/students")

    conn.close()
    return render_template("student_add.html", groups=groups)


# УДАЛЕНИЕ СТУДЕНТА
@app.route("/students/delete/<int:student_id>", methods=["POST"])
@login_required(role="admin")
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM Students WHERE StudentID = ?", (student_id,))
    conn.commit()
    conn.close()
    return redirect("/students")


# --------------------------------------
# ПРЕДМЕТЫ
# --------------------------------------
@app.route("/subjects")
@login_required()
def subjects():
    conn = get_db()
    subjects = conn.execute("SELECT * FROM Subjects ORDER BY CourseYear, SubjectName").fetchall()
    conn.close()
    return render_template("subjects.html", subjects=subjects)


@app.route("/subjects/add", methods=["GET", "POST"])
@login_required(role="admin")
def add_subject():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO Subjects (SubjectName, CourseYear)
            VALUES (?, ?)
        """, (request.form["subject_name"], request.form["course_year"]))
        conn.commit()
        conn.close()
        return redirect("/subjects")

    return render_template("subject_add.html")


@app.route("/subjects/delete/<int:subject_id>", methods=["POST"])
@login_required(role="admin")
def delete_subject(subject_id):
    conn = get_db()
    conn.execute("DELETE FROM Subjects WHERE SubjectID = ?", (subject_id,))
    conn.commit()
    conn.close()
    return redirect("/subjects")


# --------------------------------------
# ГРУППЫ
# --------------------------------------
@app.route("/groups")
@login_required()
def groups():
    conn = get_db()
    groups = conn.execute("SELECT * FROM Groups ORDER BY CourseYear, GroupName").fetchall()
    conn.close()
    return render_template("groups.html", groups=groups)


@app.route("/groups/add", methods=["GET", "POST"])
@login_required(role="admin")
def add_group():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO Groups (GroupName, CourseYear, Language, Specialty)
            VALUES (?, ?, ?, ?)
        """, (request.form["group_name"],
              request.form["course_year"],
              request.form["language"],
              request.form["specialty"]))
        conn.commit()
        conn.close()
        return redirect("/groups")

    return render_template("group_add.html")


@app.route("/groups/delete/<int:group_id>", methods=["POST"])
@login_required(role="admin")
def delete_group(group_id):
    conn = get_db()
    conn.execute("DELETE FROM Groups WHERE GroupID = ?", (group_id,))
    conn.commit()
    conn.close()
    return redirect("/groups")


# --------------------------------------
# ПРЕПОДАВАТЕЛИ
# --------------------------------------
@app.route("/teachers")
@login_required()
def teachers():
    conn = get_db()
    teachers = conn.execute("SELECT * FROM Teachers ORDER BY FullName").fetchall()
    conn.close()
    return render_template("teachers.html", teachers=teachers)


@app.route("/teachers/add", methods=["GET", "POST"])
@login_required(role="admin")
def add_teacher():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO Teachers (FullName, Position)
            VALUES (?, ?)
        """, (request.form["fullname"], request.form["position"]))
        conn.commit()
        conn.close()
        return redirect("/teachers")

    return render_template("teacher_add.html")


@app.route("/teachers/delete/<int:teacher_id>", methods=["POST"])
@login_required(role="admin")
def delete_teacher(teacher_id):
    conn = get_db()
    conn.execute("DELETE FROM Teachers WHERE TeacherID = ?", (teacher_id,))
    conn.commit()
    conn.close()
    return redirect("/teachers")


# --------------------------------------
# ГЛОБАЛЬНЫЙ ПОИСК
# --------------------------------------
@app.route("/search")
@login_required()
def global_search():
    query = request.args.get("q", "").strip()

    conn = get_db()

    students = conn.execute("""
        SELECT S.StudentID, S.FullName, S.Nationality, G.GroupName
        FROM Students S
        JOIN Groups G ON S.GroupID = G.GroupID
        WHERE S.FullName LIKE ? OR S.Nationality LIKE ? OR G.GroupName LIKE ?
    """, (f"%{query}%", f"%{query}%", f"%{query}%")).fetchall()

    subjects = conn.execute("""
        SELECT * FROM Subjects WHERE SubjectName LIKE ?
    """, (f"%{query}%",)).fetchall()

    teachers = conn.execute("""
        SELECT * FROM Teachers WHERE FullName LIKE ? OR Position LIKE ?
    """, (f"%{query}%", f"%{query}%")).fetchall()

    groups = conn.execute("""
        SELECT * FROM Groups WHERE GroupName LIKE ? OR Language LIKE ?
    """, (f"%{query}%", f"%{query}%")).fetchall()

    conn.close()

    return render_template("search.html",
                           students=students,
                           subjects=subjects,
                           teachers=teachers,
                           groups=groups,
                           query=query)


# --------------------------------------
# СТАРТ
# --------------------------------------
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)
