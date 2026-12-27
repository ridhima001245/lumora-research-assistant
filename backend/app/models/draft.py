import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class PaperDraft(Base):
    __tablename__ = "paper_drafts"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    target_venue = Column(String(255), default="Conference / Journal (IEEE/ACM/NeurIPS/ACL)")
    
    # Paper Sections (Section 1.1 - 1.4 & 4 of synopsis)
    abstract = Column(Text, nullable=True)
    introduction = Column(Text, nullable=True)
    related_work = Column(Text, nullable=True)
    problem_formulation = Column(Text, nullable=True)
    proposed_methodology = Column(Text, nullable=True)
    experimental_setup = Column(Text, nullable=True)
    conclusion_and_future_work = Column(Text, nullable=True)
    
    # Generated citations / BibTeX
    bibtex_references = Column(Text, nullable=True)
    full_latex_document = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.datetime.utcnow, onupdate=datetime.datetime.utcnow)

    project = relationship("Project", back_populates="paper_drafts")
