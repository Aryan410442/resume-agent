
from pathlib import Path

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
)
from sqlalchemy.orm import Session

from app.api.auth import get_current_user
from app.database.session import get_db
from app.database.models.user import User
from app.database.models.resume import Resume
from app.schemas.resume import ResumeResponse
from app.services.resume_storage import save_resume


router = APIRouter(
    prefix="/api/resumes",
    tags=["Resumes"]
)


@router.post(
    "/upload",
    response_model=ResumeResponse,
    status_code=201
)
async def upload_resume(
    file: UploadFile = File(...),
    target_role: str = Form(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    metadata = await save_resume(file)

    try:
        resume = Resume(
            user_id=current_user.id,
            filename=metadata["filename"],
            target_role=target_role,
            file_path=metadata["file_path"],
            content_type=metadata["content_type"],
            file_size=metadata["file_size"],
        )

        db.add(resume)
        db.commit()
        db.refresh(resume)

        return resume

    except Exception:
        db.rollback()

        # Remove saved file if database insertion fails
        stored_path = Path(metadata["file_path"])
        from app.services.resume_storage import RESUME_STORAGE_DIR

        (RESUME_STORAGE_DIR / stored_path.name).unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Could not save resume information"
        )
