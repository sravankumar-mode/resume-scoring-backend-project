from sqlalchemy import Column, String, Text, Float, Boolean, ARRAY, JSON, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from core.database import Base
import uuid

class JobDescription(Base):
    __tablename__ = "job_descriptions"

    job_id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_title = Column(Text)
    job_overview = Column(Text)
    responsibilities = Column(Text)

    required_skills = Column(ARRAY(String))
    preferred_skills = Column(ARRAY(String))

    education = Column(Text)
    certifications = Column(Text)
    job_location = Column(Text)
    employment_type = Column(Text)
    min_experience = Column(Float)

    jd_raw_text = Column(Text)
    jd_json = Column(JSON)

    is_valid = Column(Boolean, default=True)
    invalid_reason = Column(Text)

    created_at = Column(TIMESTAMP, server_default=func.now())
