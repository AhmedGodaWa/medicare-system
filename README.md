# MediCare — Healthcare Appointment & Management System

**Course:** CSE232 / CSE242 — Advanced Software Engineering  
**Student:** Ahmed Mohamed Goda (`2023030103`)

## Architecture & Design Patterns
- **Layered Architecture:** Presentation (`medicare/templates`), Controller (`app.py`), Service (`medicare/services.py`), Repository (`medicare/repositories.py`), Database (`medicare/database.py`).
- **Factory Pattern:** `AppointmentFactory` creates `Regular`, `Emergency`, and `FollowUp` visit specifications.
- **Strategy Pattern:** `BillingContext` applies `StandardBilling`, `InsuranceBilling`, or `FreeFollowUpBilling`.
- **Observer Pattern:** `AppointmentEventSubject` triggers automated user notifications on booking, completion, or cancellation.
- **Repository Pattern:** Isolates SQLite parameterized queries from business logic.

## Run Locally
```bash
python app.py
```
Open `http://127.0.0.1:5000` (Demo password for all accounts: `123456`).

## Run Tests & Linter
```bash
pytest -v
flake8 medicare app.py tests --max-line-length=120
```
