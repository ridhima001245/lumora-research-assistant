import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.orm import relationship
from app.database import Base

class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    # Relationships
    papers = relationship("Paper", back_populates="project", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="project", cascade="all, delete-orphan")
    literature_reviews = relationship("LiteratureReview", back_populates="project", cascade="all, delete-orphan")
    research_gaps = relationship("ResearchGap", back_populates="project", cascade="all, delete-orphan")
    paper_drafts = relationship("PaperDraft", back_populates="project", cascade="all, delete-orphan")
