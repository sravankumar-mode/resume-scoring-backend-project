# api/resume_routes.py

from fastapi import APIRouter, UploadFile, Depends
from sqlalchemy.orm import Session
from core.database import get_db
from services.resume_parser import extract_resume_text
from services.resume_validator import validate_resume
from services.resume_extractor import extract_resume_fields
from services.resume_repository import save_resume
import os

router = APIRouter(prefix="/resume")

UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_resume(file: UploadFile, db: Session = Depends(get_db)):
    
    # Save file locally
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        f.write(await file.read())

    # Extract BOTH text + embedded links from PDF
    parsed = extract_resume_text(file_path)
    raw_text = parsed["text"]
    candidate_links = parsed["links"]

    # Combine text + pre-extracted URLs for LLM parsing
    text_for_llm = raw_text
    if candidate_links:
        text_for_llm += "\n\nExtracted_Links:\n" + "\n".join(candidate_links)

    # 1. Validate resume quality
    validation = validate_resume(raw_text)

    if not validation["is_valid"]:
        saved = save_resume(
            db=db,
            resume_data={},
            raw_text=raw_text,
            file_path=file_path,
            validation=validation
        )
        return {
            "status": "invalid_resume",
            "reason": validation["reason"],
            "resume_id": saved.resume_id
        }

    # 2. Extract structured fields (LLM + link merging)
    resume_data = extract_resume_fields(text_for_llm, candidate_links)

    # 3. Save into DB
    saved_resume = save_resume(
        db=db,
        resume_data=resume_data,
        raw_text=raw_text,
        file_path=file_path,
        validation=validation
    )

    return {
        "status": "success",
        "resume_id": saved_resume.resume_id,
        "resume_data": resume_data,
        "validation": validation
    }
