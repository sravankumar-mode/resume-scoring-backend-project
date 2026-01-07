# jd_repository.py

from sqlalchemy.orm import Session
from models.job_descriptions import JobDescription

def save_jd(db: Session, jd_data: dict, jd_text: str, validation: dict):
    jd = JobDescription(
        job_title=jd_data.get("job_title"),
        job_overview=jd_data.get("job_overview"),
        responsibilities=jd_data.get("responsibilities"),
        required_skills=jd_data.get("required_skills"),
        preferred_skills=jd_data.get("preferred_skills"),
        education=jd_data.get("education"),
        certifications=jd_data.get("certifications"),
        job_location=jd_data.get("job_location"),
        employment_type=jd_data.get("employment_type"),
        min_experience=jd_data.get("min_experience"),
        jd_raw_text=jd_text,
        jd_json=jd_data,
        is_valid=validation["is_valid"],
        invalid_reason=validation["invalid_reason"]
    )

    db.add(jd)
    db.commit()
    db.refresh(jd)
    return jd
