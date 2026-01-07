# api/match_routes.py

from fastapi import APIRouter, UploadFile, BackgroundTasks, HTTPException
from services.resume_parser import extract_resume_text
from services.resume_extractor import extract_resume_fields
from services.jd_parser import extract_jd_text
from services.jd_extractor import extract_jd_fields
from services.scoring_service import compute_match_score

# NEW: Import validators
from services.jd_validator import validate_jd
from services.resume_validator import validate_resume

from core.database import SessionLocal
from models.match_score import MatchScore

import os

router = APIRouter(prefix="/match")

UPLOAD_DIR = "uploads/match"
os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/score")
async def score_resume_against_jd(
    jd_file: UploadFile,
    resume_file: UploadFile,
    background_tasks: BackgroundTasks
):

    # -----------------------------
    # Save files locally
    # -----------------------------
    jd_path = os.path.join(UPLOAD_DIR, jd_file.filename)
    resume_path = os.path.join(UPLOAD_DIR, resume_file.filename)

    with open(jd_path, "wb") as f:
        f.write(await jd_file.read())

    with open(resume_path, "wb") as f:
        f.write(await resume_file.read())

    # -----------------------------
    # Parse JD
    # -----------------------------
    jd_text = extract_jd_text(jd_path)

    # Run JD Validator BEFORE extraction
    jd_validation = validate_jd(jd_text)
    if not jd_validation.get("is_valid", False):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid JD: {jd_validation.get('invalid_reason', 'Unknown error')}"
        )

    jd_data = extract_jd_fields(jd_text)

    # -----------------------------
    # Parse Resume
    # -----------------------------
    parsed_resume = extract_resume_text(resume_path)
    resume_text = parsed_resume["text"]
    links = parsed_resume["links"]

    if links:
        resume_text += "\n\nExtracted_Links:\n" + "\n".join(links)

    # Run Resume Validator BEFORE extraction
    resume_validation = validate_resume(resume_text)
    if not resume_validation.get("is_valid", False):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid Resume: {resume_validation.get('reason', 'Unknown error')}"
        )

    resume_data = extract_resume_fields(resume_text, links)

    # -----------------------------
    # Score
    # -----------------------------
    score_result = compute_match_score(jd_data, resume_data)

    # -----------------------------
    # Prepare safe variables for background thread
    # -----------------------------
    jd_filename = jd_file.filename
    resume_filename = resume_file.filename
    final_score = score_result["final_score"]
    breakdown = score_result["breakdown"]
    verdict = score_result["verdict"]
    candidate_name = resume_data.get("candidate_name", "")

    # -----------------------------
    # Background DB save
    # -----------------------------
    def save_to_db(
        jd_filename,
        resume_filename,
        jd_data,
        resume_data,
        final_score,
        breakdown,
        verdict,
        candidate_name
    ):
        session = SessionLocal()
        try:
            new_record = MatchScore(
                jd_file_name=jd_filename,
                resume_file_name=resume_filename,
                jd_data=jd_data,
                resume_data=resume_data,
                score=final_score,
                breakdown=breakdown,
                verdict=verdict,
                candidate_name=candidate_name,
            )
            session.add(new_record)
            session.commit()
        except Exception as e:
            print("❌ Background DB Save Error:", e)
        finally:
            session.close()

    background_tasks.add_task(
        save_to_db,
        jd_filename,
        resume_filename,
        jd_data,
        resume_data,
        final_score,
        breakdown,
        verdict,
        candidate_name
    )

    # -----------------------------
    # Return fast response
    # -----------------------------
    return {
        "status": "success",
        "score": final_score,
        "breakdown": breakdown,
        "verdict": verdict,
        "jd_data": jd_data,
        "resume_data": resume_data
    }


# ================================================================================
# GET: ALL MATCHES
# ================================================================================
@router.get("/history_matches")
def get_all_matches():
    session = SessionLocal()
    try:
        records = session.query(MatchScore).order_by(MatchScore.created_at.desc()).all()

        return {
            "status": "success",
            "count": len(records),
            "results": [
                {
                    "id": r.id,
                    "candidate_name": r.candidate_name,
                    "score": r.score,
                    "verdict": r.verdict,
                    "breakdown": r.breakdown,
                    "jd_data": r.jd_data,
                    "resume_data": r.resume_data,
                    "jd_file_name": r.jd_file_name,
                    "resume_file_name": r.resume_file_name,
                    "created_at": r.created_at
                }
                for r in records
            ]
        }
    finally:
        session.close()


# ================================================================================
# GET: SINGLE MATCH
# ================================================================================
@router.get("/history_matches/{match_id}")
async def get_single_match(match_id: int):
    session = SessionLocal()
    try:
        record = session.query(MatchScore).filter(MatchScore.id == match_id).first()

        if not record:
            return {"status": "error", "message": "Match not found"}

        return {
            "status": "success",
            "result": {
                "id": record.id,
                "candidate_name": record.candidate_name,
                "score": record.score,
                "verdict": record.verdict,
                "breakdown": record.breakdown,
                "jd_data": record.jd_data,
                "resume_data": record.resume_data,
                "jd_file_name": record.jd_file_name,
                "resume_file_name": record.resume_file_name,
                "created_at": record.created_at
            }
        }
    finally:
        session.close()
