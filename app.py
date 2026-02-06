from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# Database холболт
def get_db():
    return sqlite3.connect("database.db")

# Database ба хүснэгт үүсгэх
with get_db() as con:
    cur = con.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS branch (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS employee (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        branch_id INTEGER,
        FOREIGN KEY(branch_id) REFERENCES branch(id)
    )
    """)
    # Default салбарууд
    cur.execute("INSERT OR IGNORE INTO branch (id, name) VALUES (1, 'Төв салбар')")
    cur.execute("INSERT OR IGNORE INTO branch (id, name) VALUES (2, 'Дархан салбар')")
    con.commit()

# Index page - Add / Read
@app.route("/", methods=["GET", "POST"])
def index():
    con = get_db()
    cur = con.cursor()

    if request.method == "POST":
        name = request.form["name"]
        branch = request.form["branch"]
        cur.execute("INSERT INTO employee (name, branch_id) VALUES (?, ?)", (name, branch))
        con.commit()
        return redirect(url_for("index"))

    cur.execute("""
    SELECT employee.id, employee.name, branch.name
    FROM employee
    JOIN branch ON employee.branch_id = branch.id
    """)
    employees = cur.fetchall()

    cur.execute("SELECT * FROM branch")
    branches = cur.fetchall()

    return render_template("index.html", employees=employees, branches=branches)

# Edit page - Update
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit(id):
    con = get_db()
    cur = con.cursor()
    cur.execute("SELECT id, name, branch_id FROM employee WHERE id=?", (id,))
    employee = cur.fetchone()

    if request.method == "POST":
        name = request.form["name"]
        branch = request.form["branch"]
        cur.execute("UPDATE employee SET name=?, branch_id=? WHERE id=?", (name, branch, id))
        con.commit()
        return redirect(url_for("index"))

    cur.execute("SELECT * FROM branch")
    branches = cur.fetchall()
    return render_template("edit.html", employee=employee, branches=branches)

# Delete
@app.route("/delete/<int:id>")
def delete(id):
    con = get_db()
    cur = con.cursor()
    cur.execute("DELETE FROM employee WHERE id=?", (id,))
    con.commit()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
