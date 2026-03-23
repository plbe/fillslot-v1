from __future__ import annotations

from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest
from sqlalchemy import select

pytest.importorskip("psycopg")

from app.models.appointment import Appointment, AppointmentStatus
from app.models.patient import Patient
from app.models.practice import Practice
from app.models.reminder import Reminder, ReminderResponseStatus
from app.models.slot_offer import SlotOffer, SlotOfferStatus
from app.models.user import User
from app.models.waitlist import WaitlistEntry


def _register(client, email: str, practice_name: str) -> tuple[str, UUID]:
    response = client.post(
        "/api/v1/auth/register",
        json={
            "practice_name": practice_name,
            "email": email,
            "password": "password123",
        },
    )
    assert response.status_code == 201
    body = response.json()
    return body["access_token"], UUID(body["practice"]["id"])


def _auth_headers(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _build_csv(slot_start: datetime, appointment_type: str = "Consult") -> str:
    slot_end = slot_start + timedelta(minutes=30)
    candidate_1_start = slot_start + timedelta(days=1)
    candidate_2_start = slot_start + timedelta(days=2)

    rows = [
        (
            "slot-ext",
            "Owner",
            "One",
            "owner@example.com",
            appointment_type,
            slot_start,
            slot_end,
            "Dr Match",
            "Room A",
        ),
        (
            "cand-ext-1",
            "Alice",
            "Two",
            "alice@example.com",
            appointment_type,
            candidate_1_start,
            candidate_1_start + timedelta(minutes=30),
            "Dr Match",
            "Room A",
        ),
        (
            "cand-ext-2",
            "Bob",
            "Three",
            "bob@example.com",
            appointment_type,
            candidate_2_start,
            candidate_2_start + timedelta(minutes=30),
            "Dr Match",
            "Room A",
        ),
    ]

    lines = [
        "external_id,patient_first_name,patient_last_name,patient_email,appointment_type,start_time,end_time,provider_name,location_name"
    ]
    for row in rows:
        lines.append(
            ",".join(
                [
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    row[4],
                    row[5].strftime("%Y-%m-%d %H:%M:%S"),
                    row[6].strftime("%Y-%m-%d %H:%M:%S"),
                    row[7],
                    row[8],
                ]
            )
        )
    return "\n".join(lines)


def _import_csv(client, token: str, csv_text: str) -> dict:
    response = client.post(
        "/api/v1/imports/csv",
        headers=_auth_headers(token),
        files={"file": ("appointments.csv", csv_text, "text/csv")},
    )
    assert response.status_code == 201
    return response.json()


def _create_waitlist_entry(client, token: str, payload: dict) -> dict:
    response = client.post("/api/v1/waitlist", headers=_auth_headers(token), json=payload)
    assert response.status_code == 201
    return response.json()


def test_registration_creates_practice_and_admin_user(client, db_session):
    token, practice_id = _register(client, "admin1@example.com", "Practice One")
    assert token

    practice = db_session.scalar(select(Practice).where(Practice.id == practice_id))
    assert practice is not None
    assert practice.name == "Practice One"

    user = db_session.scalar(select(User).where(User.email == "admin1@example.com"))
    assert user is not None
    assert user.practice_id == practice_id


def test_login_returns_token(client):
    _register(client, "admin2@example.com", "Practice Two")

    response = client.post(
        "/api/v1/auth/login",
        json={"email": "admin2@example.com", "password": "password123"},
    )

    assert response.status_code == 200
    assert response.json()["access_token"]


def test_csv_import_creates_patients_appointments_and_reminders(client, db_session):
    token, practice_id = _register(client, "admin3@example.com", "Practice Three")

    slot_start = datetime.now(timezone.utc) + timedelta(days=5)
    import_result = _import_csv(client, token, _build_csv(slot_start))

    assert import_result["successful_rows"] == 3
    assert import_result["failed_rows"] == 0
    assert import_result["reminders_scheduled"] >= 3

    appointments = list(db_session.scalars(select(Appointment).where(Appointment.practice_id == practice_id)).all())
    patients = list(db_session.scalars(select(Patient).where(Patient.practice_id == practice_id)).all())
    reminders = list(
        db_session.scalars(
            select(Reminder).join(Appointment).where(Appointment.practice_id == practice_id)
        ).all()
    )

    assert len(appointments) == 3
    assert len(patients) == 3
    assert len(reminders) >= 3


def test_public_confirm_endpoint_sets_appointment_confirmed(client, db_session):
    token, practice_id = _register(client, "admin4@example.com", "Practice Four")
    slot_start = datetime.now(timezone.utc) + timedelta(days=4)
    _import_csv(client, token, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    reminder = db_session.scalar(select(Reminder).where(Reminder.appointment_id == appointment.id))

    response = client.post(f"/api/v1/public/rsvp/{reminder.token}/confirm")

    assert response.status_code == 200
    db_session.refresh(appointment)
    db_session.refresh(reminder)
    assert appointment.status == AppointmentStatus.confirmed
    assert reminder.response_status == ReminderResponseStatus.confirmed


def test_public_cancel_endpoint_opens_slot_and_triggers_offer_generation(client, db_session):
    token, practice_id = _register(client, "admin5@example.com", "Practice Five")
    slot_start = datetime.now(timezone.utc) + timedelta(days=4)
    _import_csv(client, token, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    owner = db_session.scalar(select(Patient).where(Patient.email == "owner@example.com", Patient.practice_id == practice_id))
    candidate = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_id))
    reminder = db_session.scalar(select(Reminder).where(Reminder.appointment_id == appointment.id))

    assert owner is not None and candidate is not None

    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )

    response = client.post(f"/api/v1/public/rsvp/{reminder.token}/cancel")

    assert response.status_code == 200
    body = response.json()
    assert body["appointment_status"] == "open_slot"

    db_session.refresh(appointment)
    assert appointment.status == AppointmentStatus.open_slot

    offers = list(db_session.scalars(select(SlotOffer).where(SlotOffer.appointment_id == appointment.id)).all())
    assert len(offers) >= 1


def test_waitlist_matches_are_filtered_correctly(client, db_session):
    token, practice_id = _register(client, "admin6@example.com", "Practice Six")

    slot_start = datetime(2026, 3, 16, 10, 0, tzinfo=timezone.utc) + timedelta(days=21)
    _import_csv(client, token, _build_csv(slot_start, appointment_type="Therapy"))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    candidate_good = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_id))
    candidate_bad = db_session.scalar(select(Patient).where(Patient.email == "bob@example.com", Patient.practice_id == practice_id))

    provider_id = str(appointment.provider_id)
    location_id = str(appointment.location_id)
    appointment_time = appointment.start_time.timetz().replace(tzinfo=None)
    preferred_from = (datetime.combine(datetime.min.date(), appointment_time) - timedelta(hours=1)).time()
    preferred_to = (datetime.combine(datetime.min.date(), appointment_time) + timedelta(hours=1)).time()

    create_provider_response = client.post(
        "/api/v1/practices/providers",
        headers=_auth_headers(token),
        json={"name": "Dr Other"},
    )
    assert create_provider_response.status_code == 201
    wrong_provider_id = create_provider_response.json()["id"]

    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_good.id),
            "appointment_type": "Therapy",
            "preferred_weekdays": ["mon"],
            "preferred_time_from": preferred_from.isoformat(timespec="minutes"),
            "preferred_time_to": preferred_to.isoformat(timespec="minutes"),
            "provider_id": provider_id,
            "location_id": location_id,
            "active": True,
        },
    )
    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_bad.id),
            "appointment_type": "Therapy",
            "provider_id": wrong_provider_id,
            "active": True,
        },
    )

    open_slot_response = client.post(
        f"/api/v1/appointments/{appointment.id}/open-slot",
        headers=_auth_headers(token),
    )
    assert open_slot_response.status_code == 200

    offers = list(db_session.scalars(select(SlotOffer).where(SlotOffer.appointment_id == appointment.id)).all())
    assert len(offers) == 1
    waitlist_entry = db_session.scalar(select(WaitlistEntry).where(WaitlistEntry.id == offers[0].waitlist_entry_id))
    assert waitlist_entry.patient_id == candidate_good.id


def test_offer_acceptance_rebooks_appointment(client, db_session):
    token, practice_id = _register(client, "admin7@example.com", "Practice Seven")
    slot_start = datetime.now(timezone.utc) + timedelta(days=4)
    _import_csv(client, token, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    candidate = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_id))

    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )

    open_slot_response = client.post(
        f"/api/v1/appointments/{appointment.id}/open-slot",
        headers=_auth_headers(token),
    )
    assert open_slot_response.status_code == 200

    offer = db_session.scalar(select(SlotOffer).where(SlotOffer.appointment_id == appointment.id))
    accept_response = client.post(f"/api/v1/public/offer/{offer.token}/accept")

    assert accept_response.status_code == 200
    db_session.refresh(appointment)
    db_session.refresh(offer)

    assert appointment.status == AppointmentStatus.rebooked
    assert appointment.patient_id == candidate.id
    assert offer.status == SlotOfferStatus.accepted


def test_competing_offers_are_closed_after_acceptance(client, db_session):
    token, practice_id = _register(client, "admin8@example.com", "Practice Eight")
    slot_start = datetime.now(timezone.utc) + timedelta(days=4)
    _import_csv(client, token, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    candidate_1 = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_id))
    candidate_2 = db_session.scalar(select(Patient).where(Patient.email == "bob@example.com", Patient.practice_id == practice_id))

    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_1.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )
    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_2.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )

    client.post(f"/api/v1/appointments/{appointment.id}/open-slot", headers=_auth_headers(token))

    offers = list(db_session.scalars(select(SlotOffer).where(SlotOffer.appointment_id == appointment.id)).all())
    assert len(offers) == 2

    accept_response = client.post(f"/api/v1/public/offer/{offers[0].token}/accept")
    assert accept_response.status_code == 200

    for offer in offers:
        db_session.refresh(offer)

    statuses = sorted(offer.status.value for offer in offers)
    assert statuses == ["accepted", "closed"]


def test_tenant_isolation_prevents_cross_practice_access(client, db_session):
    token_a, practice_a = _register(client, "admin9@example.com", "Practice Nine")
    token_b, _ = _register(client, "admin10@example.com", "Practice Ten")

    slot_start = datetime.now(timezone.utc) + timedelta(days=5)
    _import_csv(client, token_a, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_a, Appointment.external_id == "slot-ext")
    )
    patient = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_a))

    waitlist_response = _create_waitlist_entry(
        client,
        token_a,
        {
            "patient_id": str(patient.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )

    foreign_appointment_response = client.get(
        f"/api/v1/appointments/{appointment.id}",
        headers=_auth_headers(token_b),
    )
    assert foreign_appointment_response.status_code == 404

    foreign_waitlist_response = client.get(
        f"/api/v1/waitlist/{waitlist_response['id']}",
        headers=_auth_headers(token_b),
    )
    assert foreign_waitlist_response.status_code == 404


def test_same_open_slot_cannot_be_accepted_twice(client, db_session):
    token, practice_id = _register(client, "admin11@example.com", "Practice Eleven")
    slot_start = datetime.now(timezone.utc) + timedelta(days=4)
    _import_csv(client, token, _build_csv(slot_start))

    appointment = db_session.scalar(
        select(Appointment).where(Appointment.practice_id == practice_id, Appointment.external_id == "slot-ext")
    )
    candidate_1 = db_session.scalar(select(Patient).where(Patient.email == "alice@example.com", Patient.practice_id == practice_id))
    candidate_2 = db_session.scalar(select(Patient).where(Patient.email == "bob@example.com", Patient.practice_id == practice_id))

    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_1.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )
    _create_waitlist_entry(
        client,
        token,
        {
            "patient_id": str(candidate_2.id),
            "appointment_type": appointment.appointment_type,
            "active": True,
        },
    )

    client.post(f"/api/v1/appointments/{appointment.id}/open-slot", headers=_auth_headers(token))

    offers = list(db_session.scalars(select(SlotOffer).where(SlotOffer.appointment_id == appointment.id)).all())
    assert len(offers) == 2

    first_accept = client.post(f"/api/v1/public/offer/{offers[0].token}/accept")
    second_accept = client.post(f"/api/v1/public/offer/{offers[1].token}/accept")

    assert first_accept.status_code == 200
    assert second_accept.status_code == 409

    db_session.refresh(appointment)
    for offer in offers:
        db_session.refresh(offer)

    assert appointment.status == AppointmentStatus.rebooked
    accepted_offers = [offer for offer in offers if offer.status == SlotOfferStatus.accepted]
    assert len(accepted_offers) == 1

    accepted_waitlist_entry = db_session.scalar(
        select(WaitlistEntry).where(WaitlistEntry.id == accepted_offers[0].waitlist_entry_id)
    )
    assert appointment.patient_id == accepted_waitlist_entry.patient_id
