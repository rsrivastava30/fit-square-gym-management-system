from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
import csv
from io import StringIO
from flask import Response

app = Flask(__name__)
app.secret_key = "smart_gym_secret"

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="admin123",
        database="smart_gym_db"
    )

@app.route("/", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM admin WHERE username=%s AND password=%s",
            (username, password)
        )
        admin = cursor.fetchone()

        cursor.close()
        conn.close()

        if admin:
            session["admin"] = username
            return redirect(url_for("dashboard"))
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)

@app.route("/dashboard")
def dashboard():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_members FROM members")
    total_members = cursor.fetchone()["total_members"]

    cursor.execute("SELECT COUNT(*) AS active_members FROM members WHERE status='Active'")
    active_members = cursor.fetchone()["active_members"]

    cursor.execute("SELECT COUNT(*) AS total_trainers FROM trainers")
    total_trainers = cursor.fetchone()["total_trainers"]

    cursor.execute("SELECT IFNULL(SUM(amount),0) AS revenue FROM payments WHERE payment_status='Paid'")
    revenue = cursor.fetchone()["revenue"]

    cursor.execute("SELECT COUNT(*) AS today_attendance FROM attendance WHERE attendance_date = CURDATE() AND status='Present'")
    today_attendance = cursor.fetchone()["today_attendance"]

    cursor.execute("SELECT IFNULL(SUM(amount),0) AS pending_dues FROM payments WHERE payment_status='Pending'")
    pending_dues = cursor.fetchone()["pending_dues"]

    cursor.execute("""
        SELECT name, join_date, goal
        FROM members
        ORDER BY member_id DESC
        LIMIT 5
    """)
    recent_members = cursor.fetchall()

    cursor.execute("""
        SELECT m.name, p.amount, p.payment_status, p.payment_date, p.due_date
        FROM payments p
        JOIN members m ON p.member_id = m.member_id
        ORDER BY p.payment_id DESC
        LIMIT 5
    """)
    recent_payments = cursor.fetchall()

    cursor.execute("""
        SELECT m.name, a.status, a.attendance_date
        FROM attendance a
        JOIN members m ON a.member_id = m.member_id
        ORDER BY a.attendance_id DESC
        LIMIT 5
    """)
    recent_attendance = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "dashboard.html",
        total_members=total_members,
        active_members=active_members,
        total_trainers=total_trainers,
        revenue=revenue,
        today_attendance=today_attendance,
        recent_members=recent_members,
        recent_payments=recent_payments,
        pending_dues=pending_dues,
        recent_attendance=recent_attendance
    )

@app.route("/members")
def members():
    if "admin" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.member_id, m.name, m.age, m.gender, m.phone, m.email,
               m.join_date, m.goal, m.status, p.plan_name
        FROM members m
        LEFT JOIN membership_plans p ON m.plan_id = p.plan_id
        WHERE m.name LIKE %s OR m.phone LIKE %s OR m.goal LIKE %s
        ORDER BY m.member_id DESC
    """, (f"%{search}%", f"%{search}%", f"%{search}%"))

    members = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("members.html", members=members, search=search)


@app.route("/add_member", methods=["GET", "POST"])
def add_member():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        phone = request.form["phone"]
        email = request.form["email"]
        join_date = request.form["join_date"]
        goal = request.form["goal"]
        status = request.form["status"]
        plan_id = request.form["plan_id"]

        cursor.execute("""
            INSERT INTO members 
            (name, age, gender, phone, email, join_date, goal, status, plan_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """, (name, age, gender, phone, email, join_date, goal, status, plan_id))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("members"))

    cursor.execute("SELECT * FROM membership_plans")
    plans = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_member.html", plans=plans)


@app.route("/delete_member/<int:member_id>")
def delete_member(member_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE member_id=%s", (member_id,))
    cursor.execute("DELETE FROM fitness_progress WHERE member_id=%s", (member_id,))
    cursor.execute("DELETE FROM payments WHERE member_id=%s", (member_id,))
    cursor.execute("DELETE FROM members WHERE member_id=%s", (member_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("members"))


@app.route("/trainers")
def trainers():
    if "admin" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT * FROM trainers
        WHERE trainer_name LIKE %s OR specialization LIKE %s OR phone LIKE %s
        ORDER BY trainer_id DESC
    """, (f"%{search}%", f"%{search}%", f"%{search}%"))

    trainers = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("trainers.html", trainers=trainers, search=search)


@app.route("/add_trainer", methods=["GET", "POST"])
def add_trainer():
    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        trainer_name = request.form["trainer_name"]
        specialization = request.form["specialization"]
        phone = request.form["phone"]
        experience = request.form["experience"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO trainers (trainer_name, specialization, phone, experience)
            VALUES (%s, %s, %s, %s)
        """, (trainer_name, specialization, phone, experience))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("trainers"))

    return render_template("add_trainer.html")


@app.route("/delete_trainer/<int:trainer_id>")
def delete_trainer(trainer_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM trainers WHERE trainer_id=%s", (trainer_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("trainers"))

@app.route("/plans")
def plans():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM membership_plans ORDER BY plan_id DESC")
    plans = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("plans.html", plans=plans)


@app.route("/add_plan", methods=["GET", "POST"])
def add_plan():
    if "admin" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        plan_name = request.form["plan_name"]
        duration_months = request.form["duration_months"]
        fees = request.form["fees"]

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO membership_plans (plan_name, duration_months, fees)
            VALUES (%s, %s, %s)
        """, (plan_name, duration_months, fees))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("plans"))

    return render_template("add_plan.html")


@app.route("/delete_plan/<int:plan_id>")
def delete_plan(plan_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM membership_plans WHERE plan_id=%s", (plan_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("plans"))

@app.route("/attendance")
def attendance():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT a.attendance_id, m.name, a.attendance_date, a.status
        FROM attendance a
        JOIN members m ON a.member_id = m.member_id
        ORDER BY a.attendance_date DESC
    """)
    attendance_records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("attendance.html", attendance_records=attendance_records)


@app.route("/add_attendance", methods=["GET", "POST"])
def add_attendance():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        member_id = request.form["member_id"]
        attendance_date = request.form["attendance_date"]
        status = request.form["status"]

        cursor.execute("""
            INSERT INTO attendance (member_id, attendance_date, status)
            VALUES (%s, %s, %s)
        """, (member_id, attendance_date, status))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("attendance"))

    cursor.execute("SELECT member_id, name FROM members WHERE status='Active'")
    members = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_attendance.html", members=members)


@app.route("/delete_attendance/<int:attendance_id>")
def delete_attendance(attendance_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE attendance_id=%s", (attendance_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("attendance"))

@app.route("/fitness")
def fitness():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT f.progress_id, m.name, f.height, f.weight, f.bmi,
               f.goal, f.record_date
        FROM fitness_progress f
        JOIN members m ON f.member_id = m.member_id
        ORDER BY f.record_date DESC
    """)
    fitness_records = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("fitness.html", fitness_records=fitness_records)


@app.route("/add_fitness", methods=["GET", "POST"])
def add_fitness():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        member_id = request.form["member_id"]
        height = float(request.form["height"])
        weight = float(request.form["weight"])
        goal = request.form["goal"]
        record_date = request.form["record_date"]

        bmi = round(weight / (height * height), 2)

        cursor.execute("""
            INSERT INTO fitness_progress (member_id, height, weight, bmi, goal, record_date)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (member_id, height, weight, bmi, goal, record_date))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("fitness"))

    cursor.execute("SELECT member_id, name FROM members WHERE status='Active'")
    members = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_fitness.html", members=members)


@app.route("/delete_fitness/<int:progress_id>")
def delete_fitness(progress_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM fitness_progress WHERE progress_id=%s", (progress_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("fitness"))

@app.route("/payments")
def payments():
    if "admin" not in session:
        return redirect(url_for("login"))

    search = request.args.get("search", "")

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT pay.payment_id, m.name, p.plan_name, pay.amount,
               pay.payment_date, pay.due_date, pay.payment_status
        FROM payments pay
        JOIN members m ON pay.member_id = m.member_id
        JOIN membership_plans p ON pay.plan_id = p.plan_id
        WHERE m.name LIKE %s OR p.plan_name LIKE %s OR pay.payment_status LIKE %s
        ORDER BY pay.payment_date DESC
    """, (f"%{search}%", f"%{search}%", f"%{search}%"))

    payments = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("payments.html", payments=payments, search=search)


@app.route("/add_payment", methods=["GET", "POST"])
def add_payment():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        member_id = request.form["member_id"]
        plan_id = request.form["plan_id"]
        amount = request.form["amount"]
        payment_date = request.form["payment_date"]
        due_date = request.form["due_date"]
        payment_status = request.form["payment_status"]

        cursor.execute("""
            INSERT INTO payments
            (member_id, plan_id, amount, payment_date, due_date, payment_status)
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                member_id,
                plan_id,
                amount,
                payment_date,
                due_date,
                payment_status
            ))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("payments"))

    cursor.execute("SELECT member_id, name FROM members")
    members = cursor.fetchall()

    cursor.execute("SELECT plan_id, plan_name, fees FROM membership_plans")
    plans = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("add_payment.html", members=members, plans=plans)


@app.route("/delete_payment/<int:payment_id>")
def delete_payment(payment_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM payments WHERE payment_id=%s", (payment_id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for("payments"))

@app.route("/analytics")
def analytics():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fitness Goal Distribution
    cursor.execute("""
        SELECT goal, COUNT(*) AS count
        FROM members
        GROUP BY goal
    """)
    goal_data = cursor.fetchall()

    # Attendance Analysis
    cursor.execute("""
        SELECT status, COUNT(*) AS count
        FROM attendance
        GROUP BY status
    """)
    attendance_data = cursor.fetchall()

    # Membership Plan Distribution
    cursor.execute("""
        SELECT p.plan_name, COUNT(m.member_id) AS count
        FROM membership_plans p
        LEFT JOIN members m ON p.plan_id = m.plan_id
        GROUP BY p.plan_name
    """)
    plan_data = cursor.fetchall()

    # Revenue Status
    cursor.execute("""
        SELECT payment_status, SUM(amount) AS total
        FROM payments
        GROUP BY payment_status
    """)
    revenue_data = cursor.fetchall()

    # BMI Category Distribution
    cursor.execute("SELECT bmi FROM fitness_progress")
    bmi_records = cursor.fetchall()

    bmi_categories = {
        "Underweight": 0,
        "Normal": 0,
        "Overweight": 0,
        "Obese": 0
    }

    for record in bmi_records:
        bmi = float(record["bmi"])
        if bmi < 18.5:
            bmi_categories["Underweight"] += 1
        elif bmi < 25:
            bmi_categories["Normal"] += 1
        elif bmi < 30:
            bmi_categories["Overweight"] += 1
        else:
            bmi_categories["Obese"] += 1

    cursor.close()
    conn.close()

    return render_template(
        "analytics.html",
        goal_labels=[row["goal"] for row in goal_data],
        goal_values=[row["count"] for row in goal_data],

        attendance_labels=[row["status"] for row in attendance_data],
        attendance_values=[row["count"] for row in attendance_data],

        plan_labels=[row["plan_name"] for row in plan_data],
        plan_values=[row["count"] for row in plan_data],

        revenue_labels=[row["payment_status"] for row in revenue_data],
        revenue_values=[float(row["total"]) for row in revenue_data],

        bmi_labels=list(bmi_categories.keys()),
        bmi_values=list(bmi_categories.values())
    )

@app.route("/reports")
def reports():
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.member_id, m.name, m.age, m.gender, m.phone, m.goal, 
               m.status, p.plan_name
        FROM members m
        LEFT JOIN membership_plans p ON m.plan_id = p.plan_id
        ORDER BY m.member_id DESC
    """)
    member_report = cursor.fetchall()

    cursor.execute("""
        SELECT a.attendance_id, m.name, a.attendance_date, a.status
        FROM attendance a
        JOIN members m ON a.member_id = m.member_id
        ORDER BY a.attendance_date DESC
    """)
    attendance_report = cursor.fetchall()

    cursor.execute("""
        SELECT f.progress_id, m.name, f.height, f.weight, f.bmi,
               f.goal, f.record_date
        FROM fitness_progress f
        JOIN members m ON f.member_id = m.member_id
        ORDER BY f.record_date DESC
    """)
    fitness_report = cursor.fetchall()

    cursor.execute("""
        SELECT pay.payment_id, m.name, p.plan_name, pay.amount,
               pay.payment_date, pay.due_date, pay.payment_status
        FROM payments pay
        JOIN members m ON pay.member_id = m.member_id
        JOIN membership_plans p ON pay.plan_id = p.plan_id
        ORDER BY pay.payment_date DESC
    """)
    payment_report = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        "reports.html",
        member_report=member_report,
        attendance_report=attendance_report,
        fitness_report=fitness_report,
        payment_report=payment_report
    )

@app.route("/edit_member/<int:member_id>", methods=["GET", "POST"])
def edit_member(member_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        name = request.form["name"]
        age = request.form["age"]
        gender = request.form["gender"]
        phone = request.form["phone"]
        email = request.form["email"]
        join_date = request.form["join_date"]
        goal = request.form["goal"]
        status = request.form["status"]
        plan_id = request.form["plan_id"]

        cursor.execute("""
            UPDATE members
            SET name=%s, age=%s, gender=%s, phone=%s, email=%s,
                join_date=%s, goal=%s, status=%s, plan_id=%s
            WHERE member_id=%s
        """, (name, age, gender, phone, email, join_date, goal, status, plan_id, member_id))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("members"))

    cursor.execute("SELECT * FROM members WHERE member_id=%s", (member_id,))
    member = cursor.fetchone()

    cursor.execute("SELECT * FROM membership_plans")
    plans = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template("edit_member.html", member=member, plans=plans)

@app.route("/edit_trainer/<int:trainer_id>", methods=["GET", "POST"])
def edit_trainer(trainer_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        trainer_name = request.form["trainer_name"]
        specialization = request.form["specialization"]
        phone = request.form["phone"]
        experience = request.form["experience"]

        cursor.execute("""
            UPDATE trainers
            SET trainer_name=%s, specialization=%s, phone=%s, experience=%s
            WHERE trainer_id=%s
        """, (trainer_name, specialization, phone, experience, trainer_id))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("trainers"))

    cursor.execute("SELECT * FROM trainers WHERE trainer_id=%s", (trainer_id,))
    trainer = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_trainer.html", trainer=trainer)

@app.route("/edit_plan/<int:plan_id>", methods=["GET", "POST"])
def edit_plan(plan_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == "POST":
        plan_name = request.form["plan_name"]
        duration_months = request.form["duration_months"]
        fees = request.form["fees"]

        cursor.execute("""
            UPDATE membership_plans
            SET plan_name=%s, duration_months=%s, fees=%s
            WHERE plan_id=%s
        """, (plan_name, duration_months, fees, plan_id))

        conn.commit()
        cursor.close()
        conn.close()

        return redirect(url_for("plans"))

    cursor.execute("SELECT * FROM membership_plans WHERE plan_id=%s", (plan_id,))
    plan = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template("edit_plan.html", plan=plan)

@app.route("/edit_payment/<int:payment_id>", methods=["GET", "POST"])
def edit_payment(payment_id):
    if "admin" not in session:
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        if request.method == "POST":
            member_id = request.form["member_id"]
            plan_id = request.form["plan_id"]
            amount = request.form["amount"]
            payment_date = request.form.get("payment_date") or None
            due_date = request.form.get("due_date") or None
            payment_status = request.form["payment_status"]

            if payment_status == "Paid":
                due_date = None

            if payment_status == "Pending":
                payment_date = None

            cursor.execute("""
                UPDATE payments
                SET member_id=%s,
                    plan_id=%s,
                    amount=%s,
                    payment_date=%s,
                    due_date=%s,
                    payment_status=%s
                WHERE payment_id=%s
            """, (
                member_id,
                plan_id,
                amount,
                payment_date,
                due_date,
                payment_status,
                payment_id
            ))

            conn.commit()
            return redirect(url_for("payments"))

        cursor.execute("SELECT * FROM payments WHERE payment_id=%s", (payment_id,))
        payment = cursor.fetchone()

        cursor.execute("SELECT member_id, name FROM members")
        members = cursor.fetchall()

        cursor.execute("SELECT plan_id, plan_name, fees FROM membership_plans")
        plans = cursor.fetchall()

        return render_template(
            "edit_payment.html",
            payment=payment,
            members=members,
            plans=plans
        )

    except Exception as e:
        conn.rollback()
        raise e

    finally:
        cursor.close()
        conn.close()

@app.route("/export_members")
def export_members():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.name, m.age, m.gender, m.phone, m.email, m.join_date,
               m.goal, m.status, p.plan_name
        FROM members m
        LEFT JOIN membership_plans p ON m.plan_id = p.plan_id
    """)
    data = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["Name", "Age", "Gender", "Phone", "Email", "Join Date", "Goal", "Status", "Plan"])

    for row in data:
        writer.writerow([
            row["name"], row["age"], row["gender"], row["phone"], row["email"],
            row["join_date"], row["goal"], row["status"], row["plan_name"]
        ])

    cursor.close()
    conn.close()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=members_report.csv"}
    )


@app.route("/export_attendance")
def export_attendance():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.name, a.attendance_date, a.status
        FROM attendance a
        JOIN members m ON a.member_id = m.member_id
    """)
    data = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["Member", "Attendance Date", "Status"])

    for row in data:
        writer.writerow([row["name"], row["attendance_date"], row["status"]])

    cursor.close()
    conn.close()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=attendance_report.csv"}
    )


@app.route("/export_fitness")
def export_fitness():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.name, f.height, f.weight, f.bmi, f.goal, f.record_date
        FROM fitness_progress f
        JOIN members m ON f.member_id = m.member_id
    """)
    data = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["Member", "Height", "Weight", "BMI", "Goal", "Record Date"])

    for row in data:
        writer.writerow([
            row["name"], row["height"], row["weight"], row["bmi"], row["goal"], row["record_date"]
        ])

    cursor.close()
    conn.close()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=fitness_report.csv"}
    )


@app.route("/export_payments")
def export_payments():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT m.name, p.plan_name, pay.amount, pay.payment_date,
               pay.due_date, pay.payment_status
        FROM payments pay
        JOIN members m ON pay.member_id = m.member_id
        JOIN membership_plans p ON pay.plan_id = p.plan_id
    """)
    data = cursor.fetchall()

    output = StringIO()
    writer = csv.writer(output)

    writer.writerow(["Member", "Plan", "Amount", "Payment Date", "Due Date", "Status"])

    for row in data:
        writer.writerow([
            row["name"], row["plan_name"], row["amount"], row["payment_date"],
            row["due_date"], row["payment_status"]
        ])

    cursor.close()
    conn.close()

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment;filename=payments_report.csv"}
    )

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)