import os
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash
from medicare.database import init_db, DB_PATH
from medicare.services import MediCareService


def create_app(db_path=DB_PATH):
    app = Flask(__name__, template_folder="medicare/templates")
    app.secret_key = os.environ.get("SECRET_KEY", "medicare-ase-secret-key")
    init_db(db_path)
    service = MediCareService(db_path)

    def role_required(role):
        def decorator(fn):
            @wraps(fn)
            def wrapper(*args, **kwargs):
                if session.get("role") != role:
                    flash("Unauthorized access.", "danger")
                    return redirect(url_for("login"))
                return fn(*args, **kwargs)
            return wrapper
        return decorator

    @app.route("/")
    def index():
        role = session.get("role")
        if role == "admin":
            return redirect(url_for("admin_dashboard"))
        if role == "doctor":
            return redirect(url_for("doctor_dashboard"))
        if role == "patient":
            return redirect(url_for("patient_dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            user = service.authenticate(request.form["email"], request.form["password"])
            if user:
                session["user_id"] = user["id"]
                session["user_name"] = user["name"]
                session["role"] = user["role"]
                return redirect(url_for("index"))
            flash("Invalid credentials or inactive account.", "danger")
        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            try:
                service.register_patient(request.form["name"], request.form["email"], request.form["password"])
                flash("Registration successful! Please sign in.", "success")
                return redirect(url_for("login"))
            except ValueError as e:
                flash(str(e), "danger")
        return render_template("register.html")

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.route("/patient")
    @role_required("patient")
    def patient_dashboard():
        uid = session["user_id"]
        doctors = service.user_repo.get_all_by_role("doctor")
        appointments = service.appt_repo.get_by_patient(uid)
        notifications = service.notif_repo.get_for_user(uid)
        return render_template("patient.html", doctors=doctors, appointments=appointments, notifications=notifications)

    @app.route("/book", methods=["POST"])
    @role_required("patient")
    def book():
        try:
            service.book_appointment(
                patient_id=session["user_id"],
                doctor_id=int(request.form["doctor_id"]),
                date=request.form["date"],
                time_slot=request.form["time_slot"],
                visit_type=request.form["visit_type"],
                billing_type=request.form["billing_type"],
            )
            flash("Appointment booked successfully!", "success")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for("patient_dashboard"))

    @app.route("/cancel/<int:appt_id>", methods=["POST"])
    @role_required("patient")
    def cancel(appt_id):
        try:
            service.cancel_appointment(appt_id, session["user_id"])
            flash("Appointment cancelled.", "info")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for("patient_dashboard"))

    @app.route("/doctor")
    @role_required("doctor")
    def doctor_dashboard():
        uid = session["user_id"]
        appointments = service.appt_repo.get_by_doctor(uid)
        notifications = service.notif_repo.get_for_user(uid)
        return render_template("doctor.html", appointments=appointments, notifications=notifications)

    @app.route("/complete/<int:appt_id>", methods=["POST"])
    @role_required("doctor")
    def complete(appt_id):
        try:
            service.complete_appointment(appt_id, session["user_id"], request.form["diagnosis"])
            flash("Consultation completed and patient notified.", "success")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for("doctor_dashboard"))

    @app.route("/admin")
    @role_required("admin")
    def admin_dashboard():
        users = service.user_repo.get_all_users()
        appointments = service.appt_repo.get_all()
        return render_template("admin.html", users=users, appointments=appointments)

    @app.route("/admin/add-doctor", methods=["POST"])
    @role_required("admin")
    def add_doctor():
        try:
            service.add_doctor(
                request.form["name"],
                request.form["email"],
                request.form["password"],
                request.form["specialty"],
                float(request.form["base_fee"]),
            )
            flash("Doctor added successfully.", "success")
        except ValueError as e:
            flash(str(e), "danger")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/toggle/<int:user_id>", methods=["POST"])
    @role_required("admin")
    def toggle_user(user_id):
        service.user_repo.toggle_active(user_id)
        flash("User status updated.", "info")
        return redirect(url_for("admin_dashboard"))

    return app


if __name__ == "__main__":
    application = create_app()
    application.run(debug=True, port=5000)
