
from pathlib import Path

# import fitz
import pymupdf


# Backend root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Allowed PDF storage directory
RESUME_STORAGE_DIR = (BASE_DIR / "storage" / "resumes").resolve()

MAX_PAGES = 50


def extract_text_from_pdf(file_path: str) -> dict:
    """
    Extract text from a stored PDF resume.

    Returns extracted text and document metadata.
    """

    path = (BASE_DIR / file_path).resolve()

    # Ensure the requested file belongs to resume storage
    try:
        path.relative_to(RESUME_STORAGE_DIR)
    except ValueError:
        raise ValueError("Invalid resume file path")

    if not path.is_file():
        raise FileNotFoundError("Resume PDF not found")

    try:
        # with fitz.open(path) as document:
        with pymupdf.open(path) as document:

            if not document.is_pdf:
                raise ValueError("File is not a valid PDF")

            if document.needs_pass:
                raise ValueError("Password-protected PDFs are not supported")

            if len(document) == 0:
                raise ValueError("PDF contains no pages")

            if len(document) > MAX_PAGES:
                raise ValueError("PDF exceeds the maximum page limit")

            extracted_pages = []

            for page_number, page in enumerate(document, start=1):
                page_text = page.get_text("text")
                extracted_pages.append(page_text)

            full_text = "\n".join(extracted_pages)

            # Normalize whitespace
            full_text = " ".join(full_text.split())

            if not full_text.strip():
                raise ValueError(
                    "No readable text found. "
                    "The PDF may be scanned or image-based."
                )

            return {
                "text": full_text,
                "page_count": len(document),
                "character_count": len(full_text)
            }

    # except fitz.FileDataError as error:
    except pymupdf.FileDataError as error:
        raise ValueError("The uploaded PDF is corrupted") from error
