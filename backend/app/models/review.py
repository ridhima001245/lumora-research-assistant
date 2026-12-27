import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base

class LiteratureReview(Base):
    __tablename__ = "literature_reviews"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    summary = Column(Text, nullable=True)
    synthesis_markdown = Column(Text, nullable=False)
    # JSON containing structured comparative analysis matrix (like Table 1 in synopsis)
    # Columns: Reference, Approved Model, Domain Focus, Key Constraint, Limitations, Methodologies
    comparison_matrix_json = Column(Text, nullable=True)
    common_themes_json = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    project = relationship("Project", back_populates="literature_reviews")
