from flask import Flask, render_template, request, redirect, jsonify, send_file
import sqlite3

app = Flask(__name__, template_folder='.', static_folder='.')

# Serve CSS from same folder
@app.route('/style.css')
def css():
    return send_file("style.css")

# Database helper
def db():
    return sqlite3.connect("employees.db")

# Initialize database with sample employees
def init_db():
    con = db()
    con.execute("""
    CREATE TABLE IF NOT EXISTS employees (
        staff_id TEXT PRIMARY KEY,
        first_name TEXT,
        last_name TEXT,
        username TEXT,
        email TEXT,
        department TEXT,
        division TEXT,
        manager TEXT,
        position TEXT,
        country TEXT,
        email_status TEXT,
        join_status TEXT
    )
    """)
    con.execute("""INSERT OR IGNORE INTO employees VALUES
    ('EMP100','Ayaan','Ali','ayaan.ali','ayaan@company.com','IT','Apps','Rahul','Dev','UAE','Created','Joined'),
    ('EMP101','Maya','K','','','HR','Talent','Sara','HR Exec','UAE','Not Created','Pending')
    """)
    con.commit()

# Home page
@app.route("/")
def home():
    return render_template("employee_creation.html", active_tab="home")

# Recruitment tab
@app.route("/recruitment", methods=["GET","POST"])
def recruitment():
    con = db()
    dept = request.form.get("department","")
    div = request.form.get("division","")
    query = "SELECT * FROM employees WHERE 1=1"
    params = []
    if dept: query += " AND department=?"; params.append(dept)
    if div: query += " AND division=?"; params.append(div)
    employees = con.execute(query, params).fetchall()
    return render_template("recruitment.html", employees=employees, active_tab="recruitment")

# New Employee page
@app.route("/new_employee")
def new_employee():
    return render_template("new_employee.html", active_tab="recruitment")

# Save new employees
@app.route("/save_employees", methods=["POST"])
def save_employees():
    con = db()
    rows = zip(
        request.form.getlist("staff_id"),
        request.form.getlist("first_name"),
        request.form.getlist("last_name"),
        request.form.getlist("username"),
        request.form.getlist("email"),
        request.form.getlist("department"),
        request.form.getlist("division"),
        request.form.getlist("manager"),
        request.form.getlist("position"),
        request.form.getlist("country")
    )
    for r in rows:
        if r[0]:  # staff_id must exist
            con.execute("""
            INSERT OR IGNORE INTO employees VALUES (?,?,?,?,?,?,?,?,?,?,?,?)
            """, (*r,"Not Created","Pending"))
    con.commit()
    return redirect("/recruitment")

# Onboarding tab
@app.route("/onboarding")
def onboarding():
    con = db()
    all_emp = con.execute("SELECT * FROM employees").fetchall()
    new_emp = con.execute("SELECT * FROM employees WHERE email_status='Not Created'").fetchall()
    return render_template("onboarding.html", employees=all_emp, new_employees=new_emp, active_tab="onboarding")

# Create mailbox button
@app.route("/create_mailbox", methods=["POST"])
def create_mailbox():
    selected_ids = request.form.getlist("emp_id")
    con = db()
    for emp_id in selected_ids:
        con.execute("UPDATE employees SET email_status='Requested' WHERE staff_id=?", (emp_id,))
    con.commit()
    return jsonify({"message": "Request forwarded to ITSM for: " + ", ".join(selected_ids)})

if __name__=="__main__":
    init_db()
    app.run(debug=True)
