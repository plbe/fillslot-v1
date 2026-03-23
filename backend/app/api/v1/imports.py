from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_practice_id
from app.core.database import get_db
from app.services.csv_import_service import get_import_job, import_csv_bytes, list_import_jobs

router = APIRouter()


@router.post("/csv", status_code=status.HTTP_201_CREATED)
async def upload_csv(
    file: UploadFile = File(...),
    field_mapping: str | None = Form(default=None),
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    if not file.filename:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Filename is required")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Uploaded file is empty")

    result = import_csv_bytes(
        db=db,
        practice_id=practice_id,
        filename=file.filename,
        content=content,
        mapping_json=field_mapping,
    )

    return {
        "import_id": str(result.import_job_id),
        "filename": result.filename,
        "status": result.status,
        "total_rows": result.total_rows,
        "successful_rows": result.successful_rows,
        "failed_rows": result.failed_rows,
        "reminders_scheduled": result.reminders_scheduled,
        "error_report": result.error_report,
    }


@router.get("")
def list_imports(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    practice_id: UUID = Depends(get_current_practice_id),
    db: Session = Depends(get_db),
) -> dict:
    jobs = list_import_jobs(db=db, practice_id=practice_id, limit=limit, offset=offset)
    return {
        "items": [
            {
                "id": str(job.id),
                "filename": job.filename,
                "status": job.status,
                "total_rows": job.total_rows,
                "successful_rows": job.successful_rows,
                "failed_rows": job.failed_rows,
                "created_at": job.created_at,
                "updated_at": job.updated_at,
            }
            for job in jobs
        ]
    }


@router.get("/{import_id}")
def get_import(import_id: str, practice_id: UUID = Depends(get_current_practice_id), db: Session = Depends(get_db)) -> dict:
    try:
        import_uuid = UUID(import_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid import_id")

    import_job = get_import_job(db=db, practice_id=practice_id, import_id=import_uuid)
    if import_job is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Import not found")

    return {
        "id": str(import_job.id),
        "practice_id": str(import_job.practice_id),
        "filename": import_job.filename,
        "status": import_job.status,
        "total_rows": import_job.total_rows,
        "successful_rows": import_job.successful_rows,
        "failed_rows": import_job.failed_rows,
        "error_report": import_job.error_report,
        "created_at": import_job.created_at,
        "updated_at": import_job.updated_at,
    }
