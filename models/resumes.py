from sqlalchemy import Column, Text, Float, DateTime
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.sql import func
from core.database import Base
import uuid

class Resume(Base):
    __tablename__ = "resumes"

    resume_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Candidate info
    name = Column(Text)
    email = Column(Text)
    phone = Column(Text)
    present_address = Column(Text)
    nationality = Column(Text)

    # Experience & employment
    present_company = Column(Text)
    past_companies = Column(ARRAY(Text))
    experience = Column(Float)
    current_designation = Column(Text)

    # Skills & education
    skills = Column(ARRAY(Text))
    education = Column(Text)

    # Links
    linkedin_profile = Column(Text)
    other_social_media_profiles = Column(ARRAY(Text))
    other_links = Column(ARRAY(Text))

    # Projects JSON
    all_projects = Column(JSONB)

    # File path
    cloud_file_path = Column(Text)

    # Raw text + JSON (optional but recommended)
    resume_raw_text = Column(Text)
    resume_json = Column(JSONB)

    # Validation flags
    is_valid = Column(Text)
    invalid_reason = Column(Text)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
