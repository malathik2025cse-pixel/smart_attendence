from flask import Flask, render_template, request, redirect
import sqlite3
from datetime import date

app = Flask(__name__)

# create database
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            date TEXT,
            status TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    status = request.form['status']
    today = str(date.today())

    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO attendance (name, date, status) VALUES (?, ?, ?)",
        (name, today, status)
    )

    conn.commit()
    conn.close()

    return redirect('/dashboard')


@app.route('/dashboard')
def dashboard():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name,
        COUNT(*) as total,
        SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present
        FROM attendance
        GROUP BY name
    """)

    data = cursor.fetchall()

    report = []
    for row in data:
        name, total, present = row
        percentage = (present / total) * 100 if total > 0 else 0
        report.append((name, total, present, round(percentage, 2)))

    cursor.execute("SELECT COUNT(*) FROM attendance")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Present'")
    present = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM attendance WHERE status='Absent'")
    absent = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        report=report,
        total=total,
        present=present,
        absent=absent
    )


if __name__ == '__main__':
    app.run(debug=True)