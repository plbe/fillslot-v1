from __future__ import annotations

from uuid import UUID

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.patient import Patient
from app.services.audit_service import write_audit_log


def get_patient_export(db: Session, practice_id: UUID, patient_id: UUID) -> dict | None:
    patient = db.scalar(
        select(Patient)
        .options(selectinload(Patient.appointments), selectinload(Patient.waitlist_entries))
        .where(Patient.id == patient_id, Patient.practice_id == practice_id)
    )
    if patient is None:
        return None

    return {
        "patient": {
            "id": str(patient.id),
            "first_name": patient.first_name,
            "last_name": patient.last_name,
            "email": patient.email,
            "phone": patient.phone,
            "preferred_contact_channel": patient.preferred_contact_channel,
            "consent_status": patient.consent_status,
            "created_at": patient.created_at,
            "updated_at": patient.updated_at,
        },
        "appointments": [
            {
                "id": str(item.id),
                "appointment_type": item.appointment_type,
                "start_time": item.start_time,
                "end_time": item.end_time,
                "status": item.status.value,
            }
            for item in patient.appointments
        ],
        "waitlist_entries": [
            {
                "id": str(item.id),
                "appointment_type": item.appointment_type,
                "active": item.active,
            }
            for item in patient.waitlist_entries
        ],
    }


def anonymize_patient(db: Session, practice_id: UUID, patient_id: UUID) -> bool:
    patient = db.scalar(select(Patient).where(Patient.id == patient_id, Patient.practice_id == practice_id))
    if patient is None:
        return False

    patient.first_name = None
    patient.last_name = None
    patient.email = None
    patient.phone = None
    patient.consent_status = "revoked"
    db.add(patient)
    write_audit_log(
        db,
        practice_id=practice_id,
        entity_type="patient",
        entity_id=patient.id,
        action="patient_anonymized",
        metadata_json={"source": "privacy_api"},
    )
    db.commit()
    return True
