# jd_routes.py

from fastapi import APIRouter, UploadFile, Depends
from sqlalchemy.orm import Session
from core.database import get_db

from services.jd_parser import extract_jd_text
from services.jd_validator import validate_jd
from services.jd_extractor import extract_jd_fields
from services.jd_repository import save_jd
import os

router = APIRouter(prefix="/jd")

@router.post("/upload")
async def upload_jd(file: UploadFile, db: Session = Depends(get_db)):

    # 1. Extract text
    # file_path = f"/tmp/{file.filename}"
    UPLOAD_DIR = "uploads"
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as f:
        f.write(await file.read())

    jd_text = extract_jd_text(file_path)

    # 2. Validate JD
    validation = validate_jd(jd_text)

    # if invalid → still store, but mark invalid
    if not validation["is_valid"]:
        return {
            "status": "invalid_jd",
            "reason": validation["invalid_reason"]
        }

    # 3. Extract structured fields
    jd_data = extract_jd_fields(jd_text)

    # 4. Save in DB
    jd_record = save_jd(db, jd_data, jd_text, validation)

    return {
        "status": "success",
        "job_id": jd_record.job_id,
        "jd_data": jd_data,
        "validation": validation
    }
