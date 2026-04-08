from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

def get_db():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    return conn

# Create tables
def init_db():
    conn = get_db()
    cur = conn.cursor() 

    cur.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        email TEXT,
        password TEXT
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS performance(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT,
        subject1 INTEGER,
        subject2 INTEGER,
        subject3 INTEGER,
        subject4 INTEGER,
        subject5 INTEGER,
        subject6 INTEGER,
        average REAL,
        grade TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

@app.route("/")
def home():
    return redirect("/login")

# REGISTER
@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        cur.execute("INSERT INTO users(username,email,password) VALUES(?,?,?)",
                    (username,email,password))

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html")


# LOGIN
@app.route("/login", methods=["GET","POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        conn = get_db()
        cur = conn.cursor()

        user = cur.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email,password)
        ).fetchone()

        if user:
            session["user"] = user["username"]
            return redirect("/dashboard")

    return render_template("login.html")


# DASHBOARD
@app.route("/dashboard", methods=["GET","POST"])
def dashboard():

    if request.method == "POST":

        name = request.form["name"]
        s1 = int(request.form["s1"])
        s2 = int(request.form["s2"])
        s3 = int(request.form["s3"])
        s4 = int(request.form["s4"])
        s5 = int(request.form["s5"])
        s6 = int(request.form["s6"])

        avg = (s1+s2+s3+s4+s5+s6)/6
        
        if avg == 100:
            grade = "O"
        elif avg >= 90:
            grade = "A+"
        elif avg >= 80:
            grade = "A"
        elif avg >= 70:
            grade = "B+"
        elif avg >= 60:
            grade = "B"
        elif avg >= 50:
            grade = "C"
        else:
            grade = "Fail"

        conn = get_db()
        cur = conn.cursor()

        cur.execute("""
        INSERT INTO performance(student_name,subject1,subject2,subject3,subject4,subject5,subject6,average,grade)
        VALUES(?,?,?,?,?,?,?,?,?)
        """,(name,s1,s2,s3,s4,s5,s6,avg,grade))

        conn.commit()
        conn.close()

        return redirect("/result")

    return render_template("dashboard.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# RESULT PAGE
@app.route("/result")
def result():

    if "user" not in session:
        return redirect("/login")

    conn = get_db()
    cur = conn.cursor()

    data = cur.execute(
        "SELECT * FROM performance ORDER BY id DESC LIMIT 1"
    ).fetchone()

    conn.close()

    return render_template("result.html",data=data)

if __name__ == "__main__":
    app.run(debug=True ,port=5002)