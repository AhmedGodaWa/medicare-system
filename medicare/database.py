import sqlite3
from werkzeug.security import generate_password_hash

DB_PATH = "medicare.db"


def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path=DB_PATH):
    conn = get_connection(db_path)
    cur = conn.cursor()

    cur.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin', 'doctor', 'patient')),
        specialty TEXT DEFAULT '',
        base_fee REAL DEFAULT 200.0,
        is_active INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        doctor_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        time_slot TEXT NOT NULL,
        visit_type TEXT NOT NULL,
        billing_type TEXT NOT NULL,
        duration_mins INTEGER NOT NULL,
        final_fee REAL NOT NULL,
        status TEXT NOT NULL DEFAULT 'Scheduled',
        diagnosis TEXT DEFAULT '',
        FOREIGN KEY (patient_id) REFERENCES users(id),
        FOREIGN KEY (doctor_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        message TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    );
    """)

    existing = cur.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing == 0:
        users = [
            ("System Admin", "admin@medicare.com", generate_password_hash("123456"), "admin", "", 0.0),
            ("Dr. Sara Hassan", "sara@medicare.com", generate_password_hash("123456"), "doctor", "Cardiology", 300.0),
            ("Dr. Omar Khaled", "omar@medicare.com", generate_password_hash("123456"), "doctor", "Dermatology", 250.0),
            ("Dr. Mona Adel", "mona@medicare.com", generate_password_hash("123456"), "doctor", "Pediatrics", 200.0),
            ("Ahmed Goda", "patient@medicare.com", generate_password_hash("123456"), "patient", "", 0.0),
        ]
        cur.executemany(
            "INSERT INTO users (name, email, password_hash, role, specialty, base_fee) VALUES (?, ?, ?, ?, ?, ?)",
            users,
        )
        cur.execute(
            """INSERT INTO appointments
               (patient_id, doctor_id, date, time_slot, visit_type, billing_type, duration_mins, final_fee, status)
               VALUES (5, 2, '2026-12-10', '10:00 AM', 'Regular', 'Standard', 30, 300.0, 'Scheduled')"""
        )

    conn.commit()
    conn.close()
