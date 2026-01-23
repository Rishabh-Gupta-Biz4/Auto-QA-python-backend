import enum

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, Index, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class ReportFormat(str, enum.Enum):
    CSV = "csv"
    PDF = "pdf"
    JSON = "json"


class TestReport(Base):
    __tablename__ = "test_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    report_name = Column(String(255), nullable=False)
    report_type = Column(Enum(ReportFormat), default=ReportFormat.PDF, index=True)
    file_path = Column(String(500), nullable=True)
    summary = Column(JSON, nullable=True)
    generated_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="test_reports")
    generator = relationship("User", back_populates="test_reports", foreign_keys=[generated_by])

    __table_args__ = (
        # Single column indexes
        Index("idx_project_id", "project_id"),
        Index("idx_generated_by", "generated_by"),
        Index("idx_report_type", "report_type"),
        # Composite indexes for filtering
        Index("idx_project_type", "project_id", "report_type"),
        Index("idx_project_created", "project_id", "created_at"),
        Index("idx_generated_created", "generated_by", "created_at"),
        # Timestamp index for sorting
        Index("idx_created_at", "created_at"),
    )
