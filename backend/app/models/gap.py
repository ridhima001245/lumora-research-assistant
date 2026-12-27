import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from app.database import Base

class ResearchGap(Base):
    __tablename__ = "research_gaps"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    category = Column(String(100), nullable=False) 
    # e.g., 'Methodological Limitation', 'Contradictory Findings', 'Dataset Void', 'Unexplored Combination', 'Evaluation Gap'
    description = Column(Text, nullable=False)
    impact_justification = Column(Text, nullable=True) # Why this gap is critical
    
    # XAI Layer (Explainable AI as per Section 2.4 & Section 7.6)
    xai_reasoning = Column(Text, nullable=False) # Explainable chain of reasoning
    evidence_papers_json = Column(Text, nullable=True) # Direct citations & quoted excerpts from papers
    confidence_score = Column(Float, default=0.85)
    
    suggested_direction = Column(Text, nullable=True)
    status = Column(String(50), default="active") # active, explored, dismissed
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    project = relationship("Project", back_populates="research_gaps")
