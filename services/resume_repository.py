# services/resume_repository.py

from sqlalchemy.orm import Session
from models.resumes import Resume

def save_resume(db: Session, resume_data: dict, raw_text: str, file_path: str, validation: dict):

    resume = Resume(
        # identity fields
        name=resume_data.get("candidate_name"),
        email=resume_data.get("email"),
        phone=resume_data.get("phone"),

        # optional profile info
        present_address=resume_data.get("present_address"),
        present_company=resume_data.get("present_company"),
        past_companies=resume_data.get("past_companies"),
        experience=resume_data.get("experience_years"),

        # skills & education
        skills=resume_data.get("skills"),
        education=resume_data.get("education"),
        nationality=resume_data.get("nationality"),
        current_designation=resume_data.get("current_designation"),

        # links
        linkedin_profile=resume_data.get("linkedin_profile"),
        other_social_media_profiles=resume_data.get("other_social_media_profiles"),
        other_links=resume_data.get("other_links"),

        # projects
        all_projects=resume_data.get("projects_json"),

        # raw + json
        resume_raw_text=raw_text,
        resume_json=resume_data,

        # validation info
        is_valid=validation["is_valid"],
        invalid_reason=validation["reason"],

        # file
        cloud_file_path=file_path
    )

    db.add(resume)
    db.commit()
    db.refresh(resume)

    return resume
