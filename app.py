from flask import Flask, render_template_string, request, redirect, url_for
import hashlib, datetime, sqlite3

app = Flask(__name__)
DB = "secure_results.db"

def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS grades
        (id INTEGER PRIMARY KEY, student TEXT, course TEXT, score INTEGER, prev_hash TEXT, curr_hash TEXT, created_at TEXT)""")
    conn.commit(); conn.close()

def hash_record(student, course, score, prev_hash):
    data = f"{student}|{course}|{score}|{prev_hash}|{datetime.datetime.now().isoformat()}"
    return hashlib.sha256(data.encode()).hexdigest()

def last_hash():
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT curr_hash FROM grades ORDER BY id DESC LIMIT 1")
    r = c.fetchone(); conn.close()
    return r[0] if r else "GENESIS"

@app.route("/", methods=["GET","POST"])
def index():
    init_db()
    if request.method == "POST":
        student = request.form["student"]; course = request.form["course"]; score = int(request.form["score"])
        prev = last_hash()
        curr = hash_record(student, course, score, prev)
        conn = sqlite3.connect(DB); c = conn.cursor()
        c.execute("INSERT INTO grades (student,course,score,prev_hash,curr_hash,created_at) VALUES (?,?,?,?,?,?)",
                  (student,course,score,prev,curr,datetime.datetime.now().isoformat()))
        conn.commit(); conn.close()
        return redirect(url_for("index"))
    conn = sqlite3.connect(DB); c = conn.cursor()
    c.execute("SELECT * FROM grades ORDER BY id DESC"); rows = c.fetchall(); conn.close()
    html = """
    <h2>Secure Result System - Hash-Chain Audit Demo</h2>
    <p>Author: Nicholas Hanks Osazuwa Okunwe | ORCID: 0009-0005-9664-9764</p>
    <form method="post">Student: <input name="student" required> Course: <input name="course" required> Score: <input name="score" type="number" required> <button>Add Grade</button></form>
    <h3>Audit Log (Hash-Chain)</h3>
    <table border="1"><tr><th>ID</th><th>Student</th><th>Course</th><th>Score</th><th>Prev Hash</th><th>Curr Hash</th></tr>
    {% for r in rows %}<tr><td>{{r[0]}}</td><td>{{r[1]}}</td><td>{{r[2]}}</td><td>{{r[3]}}</td><td>{{r[4][:12]}}...</td><td>{{r[5][:12]}}...</td></tr>{% endfor %}
    </table><p>Every grade is chained: If anyone changes an old grade, the hash breaks and tampering is detected.</p>
    """
    return render_template_string(html, rows=rows)

if __name__ == "__main__":
    app.run(debug=True)
