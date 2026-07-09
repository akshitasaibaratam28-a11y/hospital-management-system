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
# ---------------- ADMIN LOGIN ----------------
@app.route("/login", methods=["POST"])
def login():

    username = request.form["username"]
    password = request.form["password"]

    if username in users and users[username] == password:
        session.clear()
        session["user"] = username
        session["role"] = "admin"
        return redirect(url_for("dashboard"))

    return "Invalid Username or Password"


# ---------------- PATIENT LOGIN ----------------
@app.route("/patient_login", methods=["GET", "POST"])
def patient_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "patient" and password == "patient123":
            session.clear()
            session["patient"] = username
            session["role"] = "patient"
            return redirect(url_for("book_appointment"))

        return "Invalid Username or Password"

    return render_template("patient_login.html")
# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session or session["user"] == "patient":
        return redirect(url_for("home"))

    total_revenue = 0

    for bill in billing_list:
        try:
            total_revenue += int(bill[4])
        except:
            pass

    return render_template(
        "dashboard.html",
        doctors=len(doctors_list),
        patients=len(patients_list),
        appointments=len(appointments_list),
        bills=len(billing_list),
        revenue=total_revenue,
        user=session["user"]
    )
# ---------------- DOCTORS ----------------
@app.route("/doctors", methods=["GET", "POST"])
def doctors():

    if "user" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search", "")

    if request.method == "POST":
        doctor = [
            request.form["doctor_id"],
            request.form["doctor_name"],
            request.form["specialization"],
            request.form["phone"],
            request.form["email"],
            request.form["experience"]
        ]

        doctors_list.append(doctor)

        return redirect(url_for("doctors"))

    if search:
        search = search.lower()

        filtered = [
            d for d in doctors_list
            if search in " ".join(d).lower()
        ]

    else:
        filtered = doctors_list

    return render_template(
        "doctors.html",
        doctors=filtered
    )
# ---------------- PATIENTS ----------------
@app.route("/patients", methods=["GET", "POST"])
def patients():

    if "user" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search", "")
    delete_id = request.args.get("delete")

    if delete_id:
        global patients_list

        patients_list = [
            p for p in patients_list
            if p[0] != delete_id
        ]

        return redirect(url_for("patients"))

    if request.method == "POST":

        patient = [

            request.form["patient_id"],
            request.form["patient_name"],
            request.form["gender"],
            request.form["age"],
            request.form["phone"],
            request.form["disease"]

        ]

        patients_list.append(patient)

        return redirect(url_for("patients"))

    if search:

        search = search.lower()

        filtered = [

            p for p in patients_list
            if search in " ".join(p).lower()

        ]

    else:

        filtered = patients_list

    return render_template(
        "patients.html",
        patients=filtered
    )
# ---------------- APPOINTMENTS ----------------
@app.route("/appointments", methods=["GET", "POST"])
def appointments():

    if "user" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search", "")

    if request.method == "POST":

        appointment = [

            request.form["app_id"],
            request.form["doctor_name"],
            request.form["patient_name"],
            request.form["date"],
            request.form["time"]

        ]

        appointments_list.append(appointment)

        return redirect(url_for("appointments"))

    if search:

        search = search.lower()

        filtered = [

            a for a in appointments_list
            if search in " ".join(a).lower()

        ]

    else:

        filtered = appointments_list

    return render_template(
        "appointments.html",
        appointments=filtered
    )
# ---------------- BILLING ----------------
@app.route("/billing", methods=["GET", "POST"])
def billing():

    if "user" not in session:
        return redirect(url_for("home"))

    search = request.args.get("search", "")

    if request.method == "POST":

        bill = [

            request.form["bill_id"],
            request.form["patient_name"],
            request.form["doctor_name"],
            request.form["treatment"],
            request.form["amount"],
            request.form["status"]

        ]

        billing_list.append(bill)

        return redirect(url_for("billing"))

    if search:

        search = search.lower()

        filtered = [

            b for b in billing_list
            if search in " ".join(b).lower()

        ]

    else:

        filtered = billing_list

    return render_template(
        "billing.html",
        bills=filtered
    )
# ---------------- REPORTS ----------------
@app.route("/reports")
def reports():

    if "user" not in session:
        return redirect(url_for("home"))

    return render_template(

        "reports.html",

        doctor_count=len(doctors_list),
        patient_count=len(patients_list),
        appointment_count=len(appointments_list),
        bill_count=len(billing_list)

    )
# ---------------- BOOK APPOINTMENT ----------------
@app.route("/book_appointment", methods=["GET", "POST"])
def book_appointment():

    if "patient" not in session:
        return redirect(url_for("patient_login"))

    if request.method == "POST":

        appointment = [

            "APP" + str(len(appointments_list) + 1),
            request.form["doctor_name"],
            request.form["patient_name"],
            request.form["date"],
            request.form["time"]

        ]

        appointments_list.append(appointment)

        return redirect(url_for("payment"))

    return render_template("book_appointment.html")
# ---------------- PAYMENT ----------------
@app.route("/payment")
def payment():

    if "patient" not in session and "user" not in session:
        return redirect(url_for("home"))

    return render_template("payment.html")
@app.route("/payment_success", methods=["POST"])
def payment_success():

    patient_name = request.form["patient_name"]
    amount = request.form["amount"]
    method = request.form["method"]

    billing_list.append([
        "BILL" + str(len(billing_list) + 1),
        patient_name,
        "Online",
        method,
        amount,
        "Paid"
    ])

    return render_template(
        "payment_success.html",
        patient_name=patient_name,
        amount=amount,
        method=method
    )
# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("home"))
# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)