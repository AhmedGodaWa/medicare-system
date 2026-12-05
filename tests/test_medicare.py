import pytest
from medicare.database import init_db
from medicare.services import MediCareService
from medicare.patterns import AppointmentFactory, BillingContext


@pytest.fixture
def service(tmp_path):
    db_file = str(tmp_path / "test_medicare.db")
    init_db(db_file)
    return MediCareService(db_file)


def test_factory_pattern_specs():
    reg = AppointmentFactory.create_spec("Regular")
    emg = AppointmentFactory.create_spec("Emergency")
    fol = AppointmentFactory.create_spec("FollowUp")
    assert reg.duration_mins == 30 and reg.fee_multiplier == 1.0
    assert emg.duration_mins == 45 and emg.fee_multiplier == 1.5
    assert fol.duration_mins == 15 and fol.fee_multiplier == 0.5


def test_strategy_pattern_billing():
    assert BillingContext.get_strategy("standard").calculate(300.0) == 300.0
    assert BillingContext.get_strategy("insurance").calculate(300.0) == 210.0
    assert BillingContext.get_strategy("free_followup").calculate(300.0) == 0.0


def test_authentication_with_hashed_passwords(service):
    assert service.authenticate("patient@medicare.com", "123456") is not None
    assert service.authenticate("patient@medicare.com", "wrongpass") is None


def test_booking_and_conflict_prevention(service):
    appt_id = service.book_appointment(5, 2, "2026-12-20", "09:00 AM", "Emergency", "insurance")
    assert appt_id > 0
    with pytest.raises(ValueError, match="Conflict Prevented"):
        service.book_appointment(5, 2, "2026-12-20", "09:00 AM", "Regular", "standard")


def test_observer_notifications_and_idor_protection(service):
    appt_id = service.book_appointment(5, 2, "2026-12-21", "11:00 AM", "Regular", "standard")
    with pytest.raises(ValueError, match="Unauthorized"):
        service.complete_appointment(appt_id, 999, "Fake Diagnosis")
    service.complete_appointment(appt_id, 2, "Mild Flu - Rest & Fluids")
    notifs = service.notif_repo.get_for_user(5)
    assert any("Completed" in n["message"] for n in notifs)
