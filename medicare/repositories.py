from medicare.database import get_connection, DB_PATH


class UserRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def find_by_email(self, email: str):
        conn = get_connection(self.db_path)
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        conn.close()
        return user

    def find_by_id(self, user_id: int):
        conn = get_connection(self.db_path)
        user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        conn.close()
        return user

    def get_all_by_role(self, role: str):
        conn = get_connection(self.db_path)
        rows = conn.execute("SELECT * FROM users WHERE role = ? AND is_active = 1", (role,)).fetchall()
        conn.close()
        return rows

    def get_all_users(self):
        conn = get_connection(self.db_path)
        rows = conn.execute("SELECT * FROM users ORDER BY role, id").fetchall()
        conn.close()
        return rows

    def create_user(self, name: str, email: str, password_hash: str, role: str, specialty="", base_fee=200.0):
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password_hash, role, specialty, base_fee) VALUES (?, ?, ?, ?, ?, ?)",
            (name, email, password_hash, role, specialty, base_fee),
        )
        conn.commit()
        uid = cur.lastrowid
        conn.close()
        return uid

    def toggle_active(self, user_id: int):
        conn = get_connection(self.db_path)
        conn.execute("UPDATE users SET is_active = CASE WHEN is_active = 1 THEN 0 ELSE 1 END WHERE id = ?", (user_id,))
        conn.commit()
        conn.close()


class AppointmentRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def is_slot_taken(self, doctor_id: int, date: str, time_slot: str) -> bool:
        conn = get_connection(self.db_path)
        row = conn.execute(
            """SELECT id FROM appointments
               WHERE doctor_id = ? AND date = ? AND time_slot = ? AND status != 'Cancelled'""",
            (doctor_id, date, time_slot),
        ).fetchone()
        conn.close()
        return row is not None

    def create(self, patient_id, doctor_id, date, time_slot, visit_type, billing_type, duration_mins, final_fee):
        conn = get_connection(self.db_path)
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO appointments
               (patient_id, doctor_id, date, time_slot, visit_type, billing_type, duration_mins, final_fee)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (patient_id, doctor_id, date, time_slot, visit_type, billing_type, duration_mins, final_fee),
        )
        conn.commit()
        appt_id = cur.lastrowid
        conn.close()
        return appt_id

    def get_by_patient(self, patient_id: int):
        conn = get_connection(self.db_path)
        rows = conn.execute(
            """SELECT a.*, d.name AS doctor_name, d.specialty
               FROM appointments a JOIN users d ON a.doctor_id = d.id
               WHERE a.patient_id = ? ORDER BY a.date DESC, a.id DESC""",
            (patient_id,),
        ).fetchall()
        conn.close()
        return rows

    def get_by_doctor(self, doctor_id: int):
        conn = get_connection(self.db_path)
        rows = conn.execute(
            """SELECT a.*, p.name AS patient_name
               FROM appointments a JOIN users p ON a.patient_id = p.id
               WHERE a.doctor_id = ? ORDER BY a.date ASC, a.id DESC""",
            (doctor_id,),
        ).fetchall()
        conn.close()
        return rows

    def get_all(self):
        conn = get_connection(self.db_path)
        rows = conn.execute(
            """SELECT a.*, p.name AS patient_name, d.name AS doctor_name
               FROM appointments a
               JOIN users p ON a.patient_id = p.id
               JOIN users d ON a.doctor_id = d.id
               ORDER BY a.id DESC"""
        ).fetchall()
        conn.close()
        return rows

    def find_by_id(self, appt_id: int):
        conn = get_connection(self.db_path)
        row = conn.execute("SELECT * FROM appointments WHERE id = ?", (appt_id,)).fetchone()
        conn.close()
        return row

    def update_status(self, appt_id: int, status: str, diagnosis: str = ""):
        conn = get_connection(self.db_path)
        conn.execute(
            "UPDATE appointments SET status = ?, diagnosis = ? WHERE id = ?",
            (status, diagnosis, appt_id),
        )
        conn.commit()
        conn.close()


class NotificationRepository:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def create(self, user_id: int, message: str):
        conn = get_connection(self.db_path)
        conn.execute("INSERT INTO notifications (user_id, message) VALUES (?, ?)", (user_id, message))
        conn.commit()
        conn.close()

    def get_for_user(self, user_id: int):
        conn = get_connection(self.db_path)
        rows = conn.execute(
            "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC LIMIT 10", (user_id,)
        ).fetchall()
        conn.close()
        return rows
