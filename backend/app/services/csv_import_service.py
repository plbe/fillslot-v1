from __future__ import annotations

import csv
import io
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.appointment import Appointment
from app.models.import_job import ImportJob
from app.models.location import Location
from app.models.patient import Patient
from app.models.provider import Provider
from app.services.reminder_service import schedule_reminders_for_appointment

REQUIRED_FIELDS = [
    "external_id",
    "patient_first_name",
    "appointment_type",
    "start_time",
    "end_time",
]

FIELD_ALIASES: dict[str, set[str]] = {
    "external_id": {"external_id", "appointment_external_id", "id"},
    "patient_first_name": {"patient_first_name", "first_name", "firstname", "patient_firstname"},
    "patient_last_name": {"patient_last_name", "last_name", "lastname", "patient_lastname"},
    "patient_email": {"patient_email", "email", "e_mail", "mail"},
    "patient_phone": {"patient_phone", "phone", "mobile", "telephone", "tel"},
    "appointment_type": {"appointment_type", "type", "visit_type"},
    "start_time": {"start_time", "start", "starts_at", "appointment_start"},
    "end_time": {"end_time", "end", "ends_at", "appointment_end"},
    "provider_name": {"provider_name", "provider", "doctor", "therapist"},
    "location_name": {"location_name", "location", "site", "room"},
    "notes": {"notes", "note", "comment"},
}

CANONICAL_FIELDS = set(FIELD_ALIASES.keys())


@dataclass
class ImportCsvResult:
    import_job_id: UUID
    filename: str
    status: str
    total_rows: int
    successful_rows: int
    failed_rows: int
    reminders_scheduled: int
    error_report: list[dict[str, Any]]


class CsvImportValidationError(Exception):
    pass


def import_csv_bytes(
    db: Session,
    *,
    practice_id: UUID,
    filename: str,
    content: bytes,
    mapping_json: str | None,
) -> ImportCsvResult:
    import_job = ImportJob(practice_id=practice_id, filename=filename, status="processing")
    db.add(import_job)
    db.commit()
    db.refresh(import_job)

    try:
        decoded = content.decode("utf-8")
    except UnicodeDecodeError:
        import_job.status = "failed"
        import_job.error_report = [{"error": "File is not valid UTF-8."}]
        db.commit()
        return _result_from_job(import_job, reminders_scheduled=0)

    stream = io.StringIO(decoded)
    reader = csv.DictReader(stream)

    if not reader.fieldnames:
        import_job.status = "failed"
        import_job.error_report = [{"error": "CSV header row is required."}]
        db.commit()
        return _result_from_job(import_job, reminders_scheduled=0)

    headers = [header for header in reader.fieldnames if header]

    try:
        field_mapping = _resolve_field_mapping(headers=headers, mapping_json=mapping_json)
    except CsvImportValidationError as err:
        import_job.status = "failed"
        import_job.error_report = [{"error": str(err)}]
        db.commit()
        return _result_from_job(import_job, reminders_scheduled=0)

    try:
        row_errors: list[dict[str, Any]] = []
        successful_rows = 0
        failed_rows = 0
        imported_appointment_ids: set[UUID] = set()

        for row_index, row in enumerate(reader, start=2):
            try:
                with db.begin_nested():
                    normalized = _normalize_row(row=row, field_mapping=field_mapping)
                    payload = _validate_and_transform_row(normalized)

                    patient = _upsert_patient(db=db, practice_id=practice_id, payload=payload)
                    provider = _resolve_provider(
                        db=db, practice_id=practice_id, provider_name=payload.get("provider_name")
                    )
                    location = _resolve_location(
                        db=db, practice_id=practice_id, location_name=payload.get("location_name")
                    )
                    appointment = _upsert_appointment(
                        db=db,
                        practice_id=practice_id,
                        patient=patient,
                        provider=provider,
                        location=location,
                        payload=payload,
                    )
                    db.flush()
                    imported_appointment_ids.add(appointment.id)

                successful_rows += 1
            except CsvImportValidationError as err:
                failed_rows += 1
                row_errors.append({"row": row_index, "error": str(err)})
            except Exception as err:  # pragma: no cover - defensive, keeps import robust
                failed_rows += 1
                row_errors.append({"row": row_index, "error": f"Unhandled row error: {err}"})

        reminders_scheduled = _schedule_reminders_for_imported_appointments(
            db=db,
            appointment_ids=imported_appointment_ids,
        )

        import_job.total_rows = successful_rows + failed_rows
        import_job.successful_rows = successful_rows
        import_job.failed_rows = failed_rows
        import_job.status = "completed" if failed_rows == 0 else "completed_with_errors"
        import_job.error_report = row_errors or None
        db.commit()
        db.refresh(import_job)

        return _result_from_job(import_job, reminders_scheduled=reminders_scheduled)
    except Exception as err:  # pragma: no cover - safety net for unexpected importer failures
        db.rollback()
        import_job.status = "failed"
        import_job.error_report = [{"error": f"Import failed unexpectedly: {err}"}]
        db.commit()
        db.refresh(import_job)
        return _result_from_job(import_job, reminders_scheduled=0)


def list_import_jobs(db: Session, practice_id: UUID, *, limit: int = 100, offset: int = 0) -> list[ImportJob]:
    stmt = (
        select(ImportJob)
        .where(ImportJob.practice_id == practice_id)
        .order_by(ImportJob.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    return list(db.scalars(stmt).all())


def get_import_job(db: Session, practice_id: UUID, import_id: UUID) -> ImportJob | None:
    stmt = select(ImportJob).where(ImportJob.practice_id == practice_id, ImportJob.id == import_id)
    return db.scalar(stmt)


def _result_from_job(import_job: ImportJob, reminders_scheduled: int) -> ImportCsvResult:
    return ImportCsvResult(
        import_job_id=import_job.id,
        filename=import_job.filename,
        status=import_job.status,
        total_rows=import_job.total_rows,
        successful_rows=import_job.successful_rows,
        failed_rows=import_job.failed_rows,
        reminders_scheduled=reminders_scheduled,
        error_report=list(import_job.error_report or []),
    )


def _resolve_field_mapping(headers: list[str], mapping_json: str | None) -> dict[str, str]:
    header_lookup = {h.lower().strip(): h for h in headers}

    if not mapping_json:
        resolved: dict[str, str] = {}
        for canonical, aliases in FIELD_ALIASES.items():
            for alias in aliases:
                if alias in header_lookup:
                    resolved[canonical] = header_lookup[alias]
                    break
        return resolved

    try:
        parsed = json.loads(mapping_json)
    except json.JSONDecodeError as err:
        raise CsvImportValidationError(f"Invalid mapping JSON: {err.msg}")

    if not isinstance(parsed, dict):
        raise CsvImportValidationError("Mapping JSON must be an object.")

    parsed_normalized = {str(k).strip().lower(): str(v).strip() for k, v in parsed.items()}

    key_canonical = all(_canonical_key_or_none(k) is not None for k in parsed_normalized.keys())
    value_canonical = all(_canonical_key_or_none(v.lower()) is not None for v in parsed_normalized.values())

    resolved: dict[str, str] = {}

    if key_canonical:
        for key, header in parsed_normalized.items():
            canonical = _canonical_key_or_none(key)
            if canonical is None:
                continue
            source_header = _resolve_header(headers=headers, expected=header)
            resolved[canonical] = source_header
        return resolved

    if value_canonical:
        for header, value in parsed_normalized.items():
            canonical = _canonical_key_or_none(value.lower())
            if canonical is None:
                continue
            source_header = _resolve_header(headers=headers, expected=header)
            resolved[canonical] = source_header
        return resolved

    raise CsvImportValidationError("Could not interpret field mapping. Use canonical fields as keys or values.")


def _resolve_header(headers: list[str], expected: str) -> str:
    for header in headers:
        if header.lower().strip() == expected.lower().strip():
            return header
    raise CsvImportValidationError(f"Mapped header '{expected}' does not exist in CSV.")


def _canonical_key_or_none(value: str) -> str | None:
    normalized = value.lower().strip()
    for canonical, aliases in FIELD_ALIASES.items():
        if normalized in aliases:
            return canonical
    return None


def _normalize_row(row: dict[str, str | None], field_mapping: dict[str, str]) -> dict[str, str]:
    normalized: dict[str, str] = {}

    for canonical in CANONICAL_FIELDS:
        raw_value: str | None = None
        mapped_header = field_mapping.get(canonical)
        if mapped_header is not None:
            raw_value = row.get(mapped_header)

        if raw_value is None:
            alias_value = _first_matching_alias_value(row=row, canonical=canonical)
            raw_value = alias_value

        normalized[canonical] = (raw_value or "").strip()

    return normalized


def _first_matching_alias_value(row: dict[str, str | None], canonical: str) -> str | None:
    aliases = FIELD_ALIASES[canonical]
    for key, value in row.items():
        if key and key.strip().lower() in aliases:
            return value
    return None


def _validate_and_transform_row(row: dict[str, str]) -> dict[str, Any]:
    missing_required = [field for field in REQUIRED_FIELDS if not row.get(field)]
    if missing_required:
        raise CsvImportValidationError(f"Missing required fields: {', '.join(sorted(missing_required))}")

    if not row.get("patient_email") and not row.get("patient_phone"):
        raise CsvImportValidationError("At least one contact field is required: patient_email or patient_phone")

    start_time = _parse_datetime(row["start_time"])
    end_time = _parse_datetime(row["end_time"])
    if end_time <= start_time:
        raise CsvImportValidationError("end_time must be greater than start_time")

    return {
        "external_id": row["external_id"],
        "patient_first_name": row["patient_first_name"],
        "patient_last_name": row.get("patient_last_name") or None,
        "patient_email": _normalize_email(row.get("patient_email")),
        "patient_phone": _normalize_phone(row.get("patient_phone")),
        "appointment_type": row["appointment_type"],
        "start_time": start_time,
        "end_time": end_time,
        "provider_name": row.get("provider_name") or None,
        "location_name": row.get("location_name") or None,
        "notes": row.get("notes") or None,
    }


def _parse_datetime(value: str) -> datetime:
    cleaned = value.strip()
    attempts: list[datetime] = []

    try:
        dt = datetime.fromisoformat(cleaned.replace("Z", "+00:00"))
        attempts.append(dt)
    except ValueError:
        pass

    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M", "%d.%m.%Y %H:%M:%S", "%d.%m.%Y %H:%M"):
        try:
            attempts.append(datetime.strptime(cleaned, fmt))
            break
        except ValueError:
            continue

    if not attempts:
        raise CsvImportValidationError(f"Invalid datetime value: {value}")

    dt = attempts[0]
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _normalize_email(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    return normalized or None


def _normalize_phone(value: str | None) -> str | None:
    if value is None:
        return None
    normalized = "".join(ch for ch in value if ch.isdigit() or ch == "+")
    return normalized or None


def _upsert_patient(db: Session, practice_id: UUID, payload: dict[str, Any]) -> Patient:
    patient_email = payload.get("patient_email")
    patient_phone = payload.get("patient_phone")

    patient: Patient | None = None
    if patient_email:
        patient = db.scalar(
            select(Patient).where(Patient.practice_id == practice_id, func.lower(Patient.email) == patient_email.lower())
        )

    if patient is None and patient_phone:
        patient = db.scalar(select(Patient).where(Patient.practice_id == practice_id, Patient.phone == patient_phone))

    if patient is None:
        patient = Patient(
            practice_id=practice_id,
            first_name=payload["patient_first_name"],
            last_name=payload.get("patient_last_name"),
            email=patient_email,
            phone=patient_phone,
            preferred_contact_channel="email" if patient_email else "phone",
        )
        db.add(patient)
        db.flush()
        return patient

    patient.first_name = payload["patient_first_name"]
    if payload.get("patient_last_name"):
        patient.last_name = payload["patient_last_name"]
    if patient_email:
        patient.email = patient_email
    if patient_phone:
        patient.phone = patient_phone
    if patient.email:
        patient.preferred_contact_channel = "email"
    elif patient.phone:
        patient.preferred_contact_channel = "phone"

    db.add(patient)
    db.flush()
    return patient


def _resolve_provider(db: Session, practice_id: UUID, provider_name: str | None) -> Provider | None:
    if not provider_name:
        return None

    normalized_name = provider_name.strip()
    provider = db.scalar(
        select(Provider).where(Provider.practice_id == practice_id, func.lower(Provider.name) == normalized_name.lower())
    )
    if provider is not None:
        return provider

    provider = Provider(practice_id=practice_id, name=normalized_name)
    db.add(provider)
    db.flush()
    return provider


def _resolve_location(db: Session, practice_id: UUID, location_name: str | None) -> Location | None:
    if not location_name:
        return None

    normalized_name = location_name.strip()
    location = db.scalar(
        select(Location).where(Location.practice_id == practice_id, func.lower(Location.name) == normalized_name.lower())
    )
    if location is not None:
        return location

    location = Location(practice_id=practice_id, name=normalized_name)
    db.add(location)
    db.flush()
    return location


def _upsert_appointment(
    db: Session,
    *,
    practice_id: UUID,
    patient: Patient,
    provider: Provider | None,
    location: Location | None,
    payload: dict[str, Any],
) -> Appointment:
    appointment = db.scalar(
        select(Appointment).where(
            Appointment.practice_id == practice_id,
            Appointment.external_id == payload["external_id"],
        )
    )

    if appointment is None:
        appointment = Appointment(
            practice_id=practice_id,
            patient_id=patient.id,
            provider_id=provider.id if provider else None,
            location_id=location.id if location else None,
            external_id=payload["external_id"],
            appointment_type=payload["appointment_type"],
            start_time=payload["start_time"],
            end_time=payload["end_time"],
            source="csv_import",
            notes=payload.get("notes"),
        )
        db.add(appointment)
        db.flush()
        return appointment

    appointment.patient_id = patient.id
    appointment.provider_id = provider.id if provider else None
    appointment.location_id = location.id if location else None
    appointment.appointment_type = payload["appointment_type"]
    appointment.start_time = payload["start_time"]
    appointment.end_time = payload["end_time"]
    appointment.source = "csv_import"
    appointment.notes = payload.get("notes")

    db.add(appointment)
    db.flush()
    return appointment


def _schedule_reminders_for_imported_appointments(db: Session, appointment_ids: set[UUID]) -> int:
    if not appointment_ids:
        return 0

    now = datetime.now(timezone.utc)
    appointments = list(
        db.scalars(select(Appointment).where(Appointment.id.in_(appointment_ids), Appointment.start_time > now)).all()
    )

    created = 0
    for appointment in appointments:
        created += schedule_reminders_for_appointment(db=db, appointment=appointment, now_utc=now)

    db.flush()
    return created
