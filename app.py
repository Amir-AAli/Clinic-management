from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "dev-secret-key"
DB_PATH = os.path.join(os.path.dirname(__file__), "clinic.db")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialization TEXT NOT NULL,
            phone TEXT
        );

        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            phone TEXT,
            address TEXT
        );

        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            appointment_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Scheduled',
            FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
        );
        """
    )
    conn.commit()
    conn.close()


@app.route("/")
def index():
    conn = get_db()
    stats = {
        "patients": conn.execute("SELECT COUNT(*) c FROM patients").fetchone()["c"],
        "doctors": conn.execute("SELECT COUNT(*) c FROM doctors").fetchone()["c"],
        "appointments": conn.execute("SELECT COUNT(*) c FROM appointments").fetchone()["c"],
    }
    upcoming = conn.execute(
        """SELECT a.*, p.name AS patient_name, d.name AS doctor_name
           FROM appointments a
           JOIN patients p ON p.id = a.patient_id
           JOIN doctors d ON d.id = a.doctor_id
           WHERE a.appointment_date >= date('now')
           ORDER BY a.appointment_date ASC LIMIT 5"""
    ).fetchall()
    conn.close()
    return render_template("index.html", stats=stats, upcoming=upcoming)


# ---------- Patients ----------
@app.route("/patients")
def patients():
    conn = get_db()
    rows = conn.execute("SELECT * FROM patients ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("patients.html", patients=rows)


@app.route("/patients/add", methods=["GET", "POST"])
def add_patient():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO patients (name, age, gender, phone, address) VALUES (?, ?, ?, ?, ?)",
            (
                request.form["name"],
                request.form.get("age") or None,
                request.form.get("gender"),
                request.form.get("phone"),
                request.form.get("address"),
            ),
        )
        conn.commit()
        conn.close()
        flash("Patient added.")
        return redirect(url_for("patients"))
    return render_template("patient_form.html", patient=None)


@app.route("/patients/<int:patient_id>/edit", methods=["GET", "POST"])
def edit_patient(patient_id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE patients SET name=?, age=?, gender=?, phone=?, address=? WHERE id=?",
            (
                request.form["name"],
                request.form.get("age") or None,
                request.form.get("gender"),
                request.form.get("phone"),
                request.form.get("address"),
                patient_id,
            ),
        )
        conn.commit()
        conn.close()
        flash("Patient updated.")
        return redirect(url_for("patients"))
    patient = conn.execute("SELECT * FROM patients WHERE id=?", (patient_id,)).fetchone()
    conn.close()
    return render_template("patient_form.html", patient=patient)


@app.route("/patients/<int:patient_id>/delete", methods=["POST"])
def delete_patient(patient_id):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (patient_id,))
    conn.commit()
    conn.close()
    flash("Patient deleted.")
    return redirect(url_for("patients"))


# ---------- Doctors ----------
@app.route("/doctors")
def doctors():
    conn = get_db()
    rows = conn.execute("SELECT * FROM doctors ORDER BY id DESC").fetchall()
    conn.close()
    return render_template("doctors.html", doctors=rows)


@app.route("/doctors/add", methods=["GET", "POST"])
def add_doctor():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO doctors (name, specialization, phone) VALUES (?, ?, ?)",
            (request.form["name"], request.form["specialization"], request.form.get("phone")),
        )
        conn.commit()
        conn.close()
        flash("Doctor added.")
        return redirect(url_for("doctors"))
    return render_template("doctor_form.html", doctor=None)


@app.route("/doctors/<int:doctor_id>/edit", methods=["GET", "POST"])
def edit_doctor(doctor_id):
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "UPDATE doctors SET name=?, specialization=?, phone=? WHERE id=?",
            (request.form["name"], request.form["specialization"], request.form.get("phone"), doctor_id),
        )
        conn.commit()
        conn.close()
        flash("Doctor updated.")
        return redirect(url_for("doctors"))
    doctor = conn.execute("SELECT * FROM doctors WHERE id=?", (doctor_id,)).fetchone()
    conn.close()
    return render_template("doctor_form.html", doctor=doctor)


@app.route("/doctors/<int:doctor_id>/delete", methods=["POST"])
def delete_doctor(doctor_id):
    conn = get_db()
    conn.execute("DELETE FROM doctors WHERE id=?", (doctor_id,))
    conn.commit()
    conn.close()
    flash("Doctor deleted.")
    return redirect(url_for("doctors"))


# ---------- Appointments ----------
@app.route("/appointments")
def appointments():
    conn = get_db()
    rows = conn.execute(
        """SELECT a.*, p.name AS patient_name, d.name AS doctor_name
           FROM appointments a
           JOIN patients p ON p.id = a.patient_id
           JOIN doctors d ON d.id = a.doctor_id
           ORDER BY a.appointment_date DESC"""
    ).fetchall()
    conn.close()
    return render_template("appointments.html", appointments=rows)


@app.route("/appointments/add", methods=["GET", "POST"])
def add_appointment():
    conn = get_db()
    if request.method == "POST":
        conn.execute(
            "INSERT INTO appointments (patient_id, doctor_id, appointment_date, reason, status) VALUES (?, ?, ?, ?, ?)",
            (
                request.form["patient_id"],
                request.form["doctor_id"],
                request.form["appointment_date"],
                request.form.get("reason"),
                request.form.get("status", "Scheduled"),
            ),
        )
        conn.commit()
        conn.close()
        flash("Appointment booked.")
        return redirect(url_for("appointments"))
    patients_list = conn.execute("SELECT * FROM patients ORDER BY name").fetchall()
    doctors_list = conn.execute("SELECT * FROM doctors ORDER BY name").fetchall()
    conn.close()
    return render_template("appointment_form.html", patients=patients_list, doctors=doctors_list, appointment=None)


@app.route("/appointments/<int:appointment_id>/status", methods=["POST"])
def update_status(appointment_id):
    conn = get_db()
    conn.execute(
        "UPDATE appointments SET status=? WHERE id=?",
        (request.form["status"], appointment_id),
    )
    conn.commit()
    conn.close()
    return redirect(url_for("appointments"))


@app.route("/appointments/<int:appointment_id>/delete", methods=["POST"])
def delete_appointment(appointment_id):
    conn = get_db()
    conn.execute("DELETE FROM appointments WHERE id=?", (appointment_id,))
    conn.commit()
    conn.close()
    flash("Appointment cancelled.")
    return redirect(url_for("appointments"))


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
