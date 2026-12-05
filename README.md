# 🏥 MediCare — Healthcare Appointment & Management System

![MediCare CI Pipeline](https://github.com/AhmedGodaWa/medicare-system/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/Python-3.12%2B-blue)
![Flask](https://img.shields.io/badge/Framework-Flask-green)
![SQLite](https://img.shields.io/badge/Database-SQLite3-lightgrey)

A lightweight, layered web application for managing clinic appointments, doctor schedules, patient medical histories, and role-based clinic administration.

---

## 🎥 Live Walkthrough Demos

### 1. Patient Portal Walkthrough (`patient_demo.mp4`)
*Demonstrates patient registration/login, doctor browsing, appointment booking using Factory & Strategy patterns, automated conflict prevention, and real-time notifications.*



https://github.com/user-attachments/assets/b5cbdf4d-91f2-47ae-9eae-64a46c4fd5ff


### 2. Doctor Portal Walkthrough (`doctor_demo.mp4`)
*Demonstrates viewing scheduled consultations, completing appointments with clinical diagnosis notes, and triggering observer notifications.*



https://github.com/user-attachments/assets/567bcac6-890d-4634-b4c6-952663eb5757


---

## Key Features & Role-Based Workflows

1. **Patient Portal:**
   - Register and sign in securely with hashed credentials.
   - Browse active doctors by specialty and base consultation fee.
   - Book appointments with customizable **Visit Types** (`Regular`, `FollowUp`, `Emergency`) and **Billing Strategies** (`Standard`, `Insurance`, `Free Follow-Up`).
   - **Automated Conflict Prevention:** Prevents double-booking the same doctor at an occupied date and time slot.
   - View appointment statuses, doctor diagnoses, and cancel upcoming bookings.
2. **Doctor Portal:**
   - View scheduled patient consultations.
   - Mark appointments as `Completed` and attach clinical diagnosis notes.
   - Receive real-time in-app notifications upon new bookings or cancellations.
3. **Admin Dashboard:**
   - Onboard new doctors with specialties and base consultation rates.
   - Manage user accounts and toggle active/suspended access (RBAC).
   - Monitor all clinic appointments across doctors and patients.

---

## System Architecture & Design Patterns

The codebase follows a **4-Tier Layered Architecture** enforcing **SOLID Principles** and separation of concerns:

```text
medicare-system/
├── app.py                     # Presentation & Controller Layer (Routes + RBAC Decorators)
├── medicare/
│   ├── services.py            # Business Logic Layer (Validation, Conflict Rules, Orchestration)
│   ├── patterns.py            # Design Patterns (Factory, Strategy, Observer)
│   ├── repositories.py        # Data Access Layer (Repository Pattern + Parameterized SQL)
│   ├── database.py            # SQLite Connection, Foreign Key Enforcement & Seed Data
│   └── templates/             # Jinja2 + Bootstrap 5 UI Templates
├── tests/
│   └── test_medicare.py       # Automated Unit & Integration Tests (PyTest)
└── .github/workflows/
    └── ci.yml                 # GitHub Actions CI/CD Pipeline (Flake8 + PyTest)
```

For detailed UML diagrams, ERD, SRS, and security threat modeling, refer to the documentation in the `docs/` directory.

### Applied Design Patterns (`medicare/patterns.py`)

- **Factory Pattern (`AppointmentFactory`):** Dynamically instantiates visit specifications (`Regular`: 30m / 1.0x, `FollowUp`: 15m / 0.5x, `Emergency`: 45m / 1.5x).
- **Strategy Pattern (`BillingContext`):** Decouples fee calculation algorithms (`StandardBilling`, `InsuranceBilling` with 30% discount, `FreeFollowUpBilling`).
- **Observer Pattern (`AppointmentEventSubject`):** Triggers automated database notifications to patients and doctors whenever appointments are booked, completed, or cancelled.
- **Repository Pattern (`UserRepository`, `AppointmentRepository`, `NotificationRepository`):** Isolates SQL queries from business logic for clean unit testing.

---

## Security Measures

- **Password Hashing:** Credentials are hashed using Werkzeug PBKDF2-SHA256 (`generate_password_hash` / `check_password_hash`).
- **SQL Injection Prevention:** All database queries use parameterized placeholders (`?`).
- **Role-Based Access Control (RBAC):** Custom `@role_required` decorators protect all admin, doctor, and patient endpoints.
- **IDOR Protection:** Ownership checks ensure patients can only cancel their own appointments and doctors can only complete consultations assigned to them.

---

## Getting Started

### 1. Clone & Setup Virtual Environment

```bash
git clone [https://github.com/AhmedGodaWa/medicare-system.git](https://github.com/AhmedGodaWa/medicare-system.git)
cd medicare-system
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

### Pre-Seeded Demo Accounts (Password: `123456`)

| Role        | Email                  | Password |
| :---------- | :--------------------- | :------- |
| **Admin**   | `admin@medicare.com`   | `123456` |
| **Doctor**  | `sara@medicare.com`    | `123456` |
| **Patient** | `patient@medicare.com` | `123456` |

---

## Automated Testing & CI/CD

Run static code analysis and automated test suites locally:

```bash
flake8 medicare app.py tests --max-line-length=120
pytest -v
```

---

## License

Copyright (c) 2026 **AhmedGodaWa**. Licensed under the [MIT License](LICENSE).
