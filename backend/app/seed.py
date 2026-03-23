from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select

import app.models  # noqa: F401
from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.appointment import Appointment, AppointmentStatus
from app.models.location import Location
from app.models.patient import Patient
from app.models.practice import Practice
from app.models.provider import Provider
from app.models.user import User, UserRole
from app.models.waitlist import WaitlistEntry
from app.services.reminder_service import schedule_reminders_for_appointment

ADMIN_EMAIL = "admin@fillslot.local"
ADMIN_PASSWORD = "password123"


def seed() -> None:
    db = SessionLocal()
    try:
        existing = db.scalar(select(User).where(func.lower(User.email) == ADMIN_EMAIL.lower()))
        if existing is not None:
            print("Seed skipped: admin user already exists.")
            return

        practice = Practice(name="Demo Dermatology", subscription_status="trial")
        admin = User(
            practice=practice,
            email=ADMIN_EMAIL,
            password_hash=hash_password(ADMIN_PASSWORD),
            role=UserRole.admin,
            is_active=True,
        )

        location_1 = Location(practice=practice, name="Main Office", address="Musterstr. 1")
        location_2 = Location(practice=practice, name="Second Office", address="Beispielweg 2")

        provider_1 = Provider(practice=practice, name="Dr. Keller", specialty="Dermatology")
        provider_2 = Provider(practice=practice, name="Dr. Braun", specialty="Dermatology")

        patient_1 = Patient(practice=practice, first_name="Anna", last_name="Meyer", email="anna@example.com")
        patient_2 = Patient(practice=practice, first_name="Lukas", last_name="Fischer", email="lukas@example.com")
        patient_3 = Patient(practice=practice, first_name="Nina", last_name="Schmidt", email="nina@example.com")
        patient_4 = Patient(practice=practice, first_name="Tom", last_name="Weber", email="tom@example.com")

        now = datetime.now(timezone.utc)

        appointments = [
            Appointment(
                practice=practice,
                patient=patient_1,
                provider=provider_1,
                location=location_1,
                external_id="seed-ext-1",
                appointment_type="Skin Check",
                start_time=now + timedelta(days=4, hours=2),
                end_time=now + timedelta(days=4, hours=2, minutes=30),
                status=AppointmentStatus.scheduled,
            ),
            Appointment(
                practice=practice,
                patient=patient_2,
                provider=provider_1,
                location=location_1,
                external_id="seed-ext-2",
                appointment_type="Skin Check",
                start_time=now + timedelta(days=5, hours=3),
                end_time=now + timedelta(days=5, hours=3, minutes=30),
                status=AppointmentStatus.scheduled,
            ),
            Appointment(
                practice=practice,
                patient=patient_3,
                provider=provider_2,
                location=location_2,
                external_id="seed-ext-3",
                appointment_type="Consultation",
                start_time=now + timedelta(days=2, hours=1),
                end_time=now + timedelta(days=2, hours=1, minutes=30),
                status=AppointmentStatus.reminder_sent,
            ),
            Appointment(
                practice=practice,
                patient=patient_4,
                provider=provider_2,
                location=location_2,
                external_id="seed-ext-4",
                appointment_type="Skin Check",
                start_time=now + timedelta(days=1, hours=4),
                end_time=now + timedelta(days=1, hours=4, minutes=30),
                status=AppointmentStatus.open_slot,
            ),
        ]

        waitlist_entries = [
            WaitlistEntry(
                practice=practice,
                patient=patient_2,
                appointment_type="Skin Check",
                preferred_weekdays=["mon", "tue", "wed", "thu", "fri"],
                provider=provider_2,
                location=location_2,
                active=True,
            ),
            WaitlistEntry(
                practice=practice,
                patient=patient_1,
                appointment_type="Skin Check",
                active=True,
            ),
        ]

        db.add_all(
            [
                practice,
                admin,
                location_1,
                location_2,
                provider_1,
                provider_2,
                patient_1,
                patient_2,
                patient_3,
                patient_4,
                *appointments,
                *waitlist_entries,
            ]
        )
        db.flush()

        reminder_count = 0
        for appointment in appointments:
            reminder_count += schedule_reminders_for_appointment(db, appointment)

        db.commit()

        print("Seed completed successfully.")
        print(f"Practice: {practice.name}")
        print(f"Admin login: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
        print(f"Appointments: {len(appointments)}")
        print(f"Waitlist entries: {len(waitlist_entries)}")
        print(f"Reminders scheduled: {reminder_count}")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
