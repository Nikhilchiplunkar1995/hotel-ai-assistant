
import logging
import uuid
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import BACKEND_DIR, ConfigurationError
from app.rag.ingestion import upload_document

router = APIRouter()
logger = logging.getLogger(__name__)

UPLOAD_DIR = BACKEND_DIR / "uploads"
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


@router.post("/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="PDF file is empty."
        )

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail="PDF must be no larger than 10 MB."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    file_path = UPLOAD_DIR / f"{uuid.uuid4().hex}.pdf"

    try:
        file_path.write_bytes(content)

        chunks = upload_document(str(file_path))

        return {
            "message": "Document uploaded successfully",
            "filename": file.filename,
            "chunks_created": chunks
        }

    except ConfigurationError as exc:
        file_path.unlink(missing_ok=True)
        logger.warning("Document upload configuration is incomplete: %s", exc)
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except Exception as exc:
        logger.exception("PDF upload processing failed")
        file_path.unlink(missing_ok=True)
        raise HTTPException(
            status_code=500,
            detail="PDF processing failed. Check the backend logs for details."
        ) from exc

    finally:
        await file.close()
