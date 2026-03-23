from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import select

pytest.importorskip("psycopg")

from app.models.appointment import Appointment, AppointmentStatus
from app.models.location import Location
from app.models.patient import Patient
from app.models.practice import Practice
from app.models.provider import Provider
from app.models.reminder import Reminder
from app.models.waitlist import WaitlistEntry
from app.services.csv_import_service import import_csv_bytes
from app.services.dashboard_service import get_dashboard_metrics
from app.services.matching_service import find_matching_waitlist_entries
from app.services.reminder_service import get_public_rsvp_by_token, schedule_reminders_for_appointment


def test_csv_import_validation_reports_missing_required_fields(db_session):
    practice = Practice(name="Practice A")
    db_session.add(practice)
    db_session.commit()

    csv_data = (
        "external_id,patient_first_name,appointment_type,start_time,patient_email\n"
        "ext-1,Anna,Consult,2030-01-01 10:00:00,anna@example.com\n"
    ).encode("utf-8")

    result = import_csv_bytes(
        db=db_session,
        practice_id=practice.id,
        filename="appointments.csv",
        content=csv_data,
        mapping_json=None,
    )

    assert result.status == "completed_with_errors"
    assert result.total_rows == 1
    assert result.successful_rows == 0
    assert result.failed_rows == 1
    assert result.error_report
    assert "Missing required fields" in result.error_report[0]["error"]


def test_reminder_scheduling_logic_creates_expected_rows(db_session):
    now = datetime(2026, 3, 10, 10, 0, tzinfo=timezone.utc)
    practice = Practice(name="Practice B")
    patient = Patient(practice=practice, first_name="Bob", email="bob@example.com")

    appointment_far = Appointment(
        practice=practice,
        patient=patient,
        appointment_type="Consult",
        start_time=now + timedelta(hours=80),
        end_time=now + timedelta(hours=81),
    )
    appointment_mid = Appointment(
        practice=practice,
        patient=patient,
        appointment_type="Consult",
        start_time=now + timedelta(hours=36),
        end_time=now + timedelta(hours=37),
    )
    appointment_near = Appointment(
        practice=practice,
        patient=patient,
        appointment_type="Consult",
        start_time=now + timedelta(hours=8),
        end_time=now + timedelta(hours=9),
    )

    db_session.add_all([practice, patient, appointment_far, appointment_mid, appointment_near])
    db_session.commit()

    assert schedule_reminders_for_appointment(db_session, appointment_far, now_utc=now) == 2
    assert schedule_reminders_for_appointment(db_session, appointment_mid, now_utc=now) == 1
    assert schedule_reminders_for_appointment(db_session, appointment_near, now_utc=now) == 1
    db_session.commit()

    reminders = list(db_session.scalars(select(Reminder).order_by(Reminder.appointment_id, Reminder.scheduled_at)).all())
    assert len(reminders) == 4


def test_matching_service_applies_filters_and_sorting(db_session):
    appointment_time = datetime(2026, 3, 16, 10, 0, tzinfo=timezone.utc)  # Monday

    practice = Practice(name="Practice C")
    provider_main = Provider(practice=practice, name="Dr Main")
    provider_other = Provider(practice=practice, name="Dr Other")
    location_main = Location(practice=practice, name="Room A")

    patient_slot = Patient(practice=practice, first_name="Slot", email="slot@example.com")
    patient_best = Patient(practice=practice, first_name="Best", email="best@example.com")
    patient_generic = Patient(practice=practice, first_name="Generic", email="generic@example.com")
    patient_wrong = Patient(practice=practice, first_name="Wrong", email="wrong@example.com")

    appointment = Appointment(
        practice=practice,
        patient=patient_slot,
        provider=provider_main,
        location=location_main,
        appointment_type="Therapy",
        start_time=appointment_time,
        end_time=appointment_time + timedelta(minutes=30),
        status=AppointmentStatus.open_slot,
    )

    entry_best = WaitlistEntry(
        practice=practice,
        patient=patient_best,
        appointment_type="Therapy",
        preferred_weekdays=["mon"],
        preferred_time_from=datetime.strptime("09:00", "%H:%M").time(),
        preferred_time_to=datetime.strptime("12:00", "%H:%M").time(),
        provider=provider_main,
        location=location_main,
        active=True,
    )
    entry_generic = WaitlistEntry(
        practice=practice,
        patient=patient_generic,
        appointment_type="Therapy",
        active=True,
    )
    entry_wrong = WaitlistEntry(
        practice=practice,
        patient=patient_wrong,
        appointment_type="Therapy",
        provider=provider_other,
        active=True,
    )

    db_session.add_all(
        [
            practice,
            provider_main,
            provider_other,
            location_main,
            patient_slot,
            patient_best,
            patient_generic,
            patient_wrong,
            appointment,
            entry_best,
            entry_generic,
            entry_wrong,
        ]
    )
    db_session.commit()

    result = find_matching_waitlist_entries(db_session, appointment=appointment, limit=3)

    assert [entry.id for entry in result] == [entry_best.id, entry_generic.id]


def test_dashboard_metrics_calculation(db_session):
    now = datetime(2026, 3, 10, 9, 0, tzinfo=timezone.utc)
    practice = Practice(name="Practice D")
    patient = Patient(practice=practice, first_name="Dana", email="dana@example.com")

    appointments = [
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(hours=1),
            end_time=now + timedelta(hours=2),
            status=AppointmentStatus.confirmed,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(hours=3),
            end_time=now + timedelta(hours=4),
            status=AppointmentStatus.scheduled,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(days=1),
            end_time=now + timedelta(days=1, hours=1),
            status=AppointmentStatus.reminder_sent,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(days=2),
            end_time=now + timedelta(days=2, hours=1),
            status=AppointmentStatus.rebooked,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(days=3),
            end_time=now + timedelta(days=3, hours=1),
            status=AppointmentStatus.no_show,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(days=4),
            end_time=now + timedelta(days=4, hours=1),
            status=AppointmentStatus.cancelled,
        ),
        Appointment(
            practice=practice,
            patient=patient,
            appointment_type="Consult",
            start_time=now + timedelta(days=5),
            end_time=now + timedelta(days=5, hours=1),
            status=AppointmentStatus.open_slot,
        ),
    ]

    db_session.add_all([practice, patient, *appointments])
    db_session.commit()

    metrics = get_dashboard_metrics(db_session, practice.id, now_utc=now)

    assert metrics.appointments_today == 2
    assert metrics.confirmed_today == 1
    assert metrics.unconfirmed_upcoming == 2
    assert metrics.cancelled_count == 1
    assert metrics.open_slots_count == 1
    assert metrics.rebooked_count == 1
    assert metrics.no_show_rate == 33.33
    assert metrics.confirmation_rate == 40.0


def test_public_rsvp_lookup_by_token(db_session):
    now = datetime.now(timezone.utc)
    practice = Practice(name="Practice E")
    patient = Patient(practice=practice, first_name="Eva", email="eva@example.com")
    appointment = Appointment(
        practice=practice,
        patient=patient,
        appointment_type="Checkup",
        start_time=now + timedelta(days=1),
        end_time=now + timedelta(days=1, hours=1),
    )
    reminder = Reminder(
        appointment=appointment,
        channel="email",
        scheduled_at=now,
        token=f"token-{uuid4()}",
    )

    db_session.add_all([practice, patient, appointment, reminder])
    db_session.commit()

    view = get_public_rsvp_by_token(db_session, reminder.token)

    assert view is not None
    assert view.token == reminder.token
    assert view.practice_name == practice.name
    assert view.appointment_status == AppointmentStatus.scheduled.value
