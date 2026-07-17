# Clinic Management System

A small Flask + SQLite web app for managing a clinic's patients, doctors, and appointments.

## Features
- Dashboard with quick stats and upcoming appointments
- Patients: add / edit / delete
- Doctors: add / edit / delete
- Appointments: book, change status (Scheduled / Completed / Cancelled), delete
- SQLite database, auto-created on first run

## Setup

```bash
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Tech
- Python / Flask
- SQLite3
- Jinja2 templates, plain CSS (no frontend framework)

## Project structure
```
clinic-management/
├── app.py
├── requirements.txt
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── patients.html / patient_form.html
│   ├── doctors.html / doctor_form.html
│   └── appointments.html / appointment_form.html
└── static/
    └── style.css
```
