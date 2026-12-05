from werkzeug.security import generate_password_hash, check_password_hash
from medicare.repositories import UserRepository, AppointmentRepository, NotificationRepository
from medicare.patterns import (
    AppointmentFactory,
    BillingContext,
    AppointmentEventSubject,
    DatabaseNotificationObserver,
)
from medicare.database import DB_PATH


class MediCareService:
    def __init__(self, db_path=DB_PATH):
        self.user_repo = UserRepository(db_path)
        self.appt_repo = AppointmentRepository(db_path)
        self.notif_repo = NotificationRepository(db_path)

        self.events = AppointmentEventSubject()
        self.events.attach(DatabaseNotificationObserver(self.notif_repo))

    def authenticate(self, email: str, password: str):
        user = self.user_repo.find_by_email(email.strip().lower())
        if not user or not user["is_active"]:
            return None
        if check_password_hash(user["password_hash"], password):
            return user
        return None

    def register_patient(self, name: str, email: str, password: str):
        if self.user_repo.find_by_email(email.strip().lower()):
            raise ValueError("Email already registered.")
        hashed = generate_password_hash(password)
        return self.user_repo.create_user(name.strip(), email.strip().lower(), hashed, "patient")

    def add_doctor(self, name: str, email: str, password: str, specialty: str, base_fee: float):
        if self.user_repo.find_by_email(email.strip().lower()):
            raise ValueError("Email already registered.")
        hashed = generate_password_hash(password)
        return self.user_repo.create_user(name.strip(), email.strip().lower(), hashed, "doctor", specialty, base_fee)

    def book_appointment(
        self, patient_id: int, doctor_id: int, date: str, time_slot: str, visit_type: str, billing_type: str
    ):
        doctor = self.user_repo.find_by_id(doctor_id)
        if not doctor or doctor["role"] != "doctor":
            raise ValueError("Selected doctor not found.")

        if self.appt_repo.is_slot_taken(doctor_id, date, time_slot):
            raise ValueError("Time slot already booked for this doctor (Conflict Prevented).")

        spec = AppointmentFactory.create_spec(visit_type)
        raw_amount = doctor["base_fee"] * spec.fee_multiplier
        strategy = BillingContext.get_strategy(billing_type)
        final_fee = strategy.calculate(raw_amount)

        appt_id = self.appt_repo.create(
            patient_id, doctor_id, date, time_slot, spec.visit_type, billing_type, spec.duration_mins, final_fee
        )

        self.events.notify(
            patient_id, f"Booked {spec.visit_type} with {doctor['name']} on {date} at {time_slot} (${final_fee})."
        )
        self.events.notify(doctor_id, f"New {spec.visit_type} appointment scheduled on {date} at {time_slot}.")
        return appt_id

    def complete_appointment(self, appt_id: int, doctor_id: int, diagnosis: str):
        appt = self.appt_repo.find_by_id(appt_id)
        if not appt or appt["doctor_id"] != doctor_id:
            raise ValueError("Unauthorized or appointment not found.")
        self.appt_repo.update_status(appt_id, "Completed", diagnosis)
        self.events.notify(appt["patient_id"], f"Appointment #{appt_id} marked Completed. Diagnosis: {diagnosis}")

    def cancel_appointment(self, appt_id: int, patient_id: int):
        appt = self.appt_repo.find_by_id(appt_id)
        if not appt or appt["patient_id"] != patient_id:
            raise ValueError("Unauthorized or appointment not found.")
        self.appt_repo.update_status(appt_id, "Cancelled", appt["diagnosis"])
        self.events.notify(appt["patient_id"], f"Appointment #{appt_id} was Cancelled.")
        self.events.notify(appt["doctor_id"], f"Appointment #{appt_id} on {appt['date']} was Cancelled.")
