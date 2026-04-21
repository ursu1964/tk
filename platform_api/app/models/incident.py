from sqlalchemy import Column, Integer, String, DateTime
from datetime import datetime

from .base import Base  # if you have a base model

class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
