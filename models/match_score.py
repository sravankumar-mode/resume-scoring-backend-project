# resume_shortlisting_backend\models\match_score.py

from sqlalchemy import Column, Integer, Float, String, JSON, DateTime
from datetime import datetime
from core.database import Base

class MatchScore(Base):
    __tablename__ = "match_score"

    id = Column(Integer, primary_key=True, autoincrement=True)
    candidate_name = Column(String)
    score = Column(Float)
    breakdown = Column(JSON)
    verdict = Column(String)
    jd_data = Column(JSON)
    resume_data = Column(JSON)
    jd_file_name = Column(String)
    resume_file_name = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
