from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = "hospital123"

# ---------------- DATA ----------------
doctors_list = []
patients_list = []
appointments_list = []
billing_list = []

# ---------------- USERS ----------------
users = {
    "admin": "admin123",
    "doctor1": "doc123",
    "reception1": "rec123",
    "staff1": "staff123",
    "nurse1": "nur123"
}

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    if username in users and users[username] == password:
        session["user"] = username
        return redirect(url_for("dashboard"))

    return "Invalid Username or Password"

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("home"))

    return render_template(
        "dashboard.html",
        doctors=len(doctors_list),
        patients=len(patients_list),
        appointments=len(appointments_list),
        bills=len(billing_list),
        user=session["user"]
    )

# ---------------- DOCTORS ----------------
@app.route("/doctors", methods=["GET", "POST"])
def doctors():
    search = request.args.get("search", "")

    if request.method == "POST":
        doctors_list.append([
            request.form["doctor_id"],
            request.form["doctor_name"],
            request.form["specialization"],
            request.form["phone"],
            request.form["email"],
            request.form["experience"]
        ])
        return redirect(url_for("doctors"))

    if search:
        search = search.lower()
        filtered = [
            d for d in doctors_list
            if search in " ".join(d).lower()
        ]
    else:
        filtered = doctors_list

    return render_template("doctors.html", doctors=filtered)

# ---------------- PATIENTS ----------------
@app.route("/patients", methods=["GET", "POST"])
def patients():
    search = request.args.get("search", "")
    delete_id = request.args.get("delete")

    if delete_id:
        global patients_list
        patients_list = [p for p in patients_list if p[0] != delete_id]
        return redirect(url_for("patients"))

    if request.method == "POST":
        patients_list.append([
            request.form["patient_id"],
            request.form["patient_name"],
            request.form["gender"],
            request.form["age"],
            request.form["phone"],
            request.form["disease"]
        ])
        return redirect(url_for("patients"))

    if search:
        search = search.lower()
        filtered = [p for p in patients_list if search in " ".join(p).lower()]
    else:
        filtered = patients_list

    return render_template("patients.html", patients=filtered)

# ---------------- APPOINTMENTS ----------------
@app.route("/appointments", methods=["GET", "POST"])
def appointments():
    search = request.args.get("search", "")

    if request.method == "POST":
        appointments_list.append([
            request.form["app_id"],
            request.form["doctor_name"],
            request.form["patient_name"],
            request.form["date"]
        ])
        return redirect(url_for("appointments"))

    if search:
        search = search.lower()
        filtered = [a for a in appointments_list if search in " ".join(a).lower()]
    else:
        filtered = appointments_list

    return render_template("appointments.html", appointments=filtered)

# ---------------- BILLING ----------------
@app.route("/billing", methods=["GET", "POST"])
def billing():
    search = request.args.get("search", "")

    if request.method == "POST":
        billing_list.append([
            request.form["bill_id"],
            request.form["patient_name"],
            request.form["doctor_name"],
            request.form["treatment"],
            request.form["amount"],
            request.form["status"]
        ])
        return redirect(url_for("billing"))

    if search:
        search = search.lower()
        filtered = [b for b in billing_list if search in " ".join(b).lower()]
    else:
        filtered = billing_list

    return render_template("billing.html", bills=filtered)

# ---------------- REPORTS ----------------
@app.route("/reports")
def reports():
    return render_template(
        "reports.html",
        doctor_count=len(doctors_list),
        patient_count=len(patients_list),
        appointment_count=len(appointments_list),
        bill_count=len(billing_list)
    )

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))

# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)