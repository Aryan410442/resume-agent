
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile


# backend/storage/resumes/
BASE_DIR = Path(__file__).resolve().parents[2]
RESUME_STORAGE_DIR = BASE_DIR / "storage" / "resumes"

MAX_FILE_SIZE = 5 * 1024 * 1024  # 5 MB
CHUNK_SIZE = 1024 * 1024  # 1 MB


async def save_resume(file: UploadFile) -> dict:
    """
    Validate and save an uploaded PDF resume.

    Returns metadata required by the database.
    """

    # Create storage directory if it doesn't exist
    RESUME_STORAGE_DIR.mkdir(parents=True, exist_ok=True)

    # Generate a unique server-side filename
    stored_filename = f"{uuid4()}.pdf"

    file_path = RESUME_STORAGE_DIR / stored_filename

    total_size = 0
    first_chunk = True

    try:
        with file_path.open("wb") as destination:

            while True:
                chunk = await file.read(CHUNK_SIZE)

                if not chunk:
                    break

                # Validate actual PDF signature
                if first_chunk:
                    first_chunk = False

                    if not chunk.startswith(b"%PDF-"):
                        raise HTTPException(
                            status_code=400,
                            detail="Uploaded file is not a valid PDF"
                        )

                total_size += len(chunk)

                # Enforce maximum upload size
                if total_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Resume must not exceed 5 MB"
                    )

                destination.write(chunk)

        if total_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty"
            )

        # Store a relative path in PostgreSQL
        relative_path = (
            Path("storage") / "resumes" / stored_filename
        )

        return {
            "filename": file.filename or "resume.pdf",
            "stored_filename": stored_filename,
            "file_path": relative_path.as_posix(),
            "content_type": "application/pdf",
            "file_size": total_size,
        }

    except Exception:
        # Remove incomplete files if anything goes wrong
        file_path.unlink(missing_ok=True)
        raise

    finally:
        await file.close()
