import enum

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class BugSeverity(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class BugStatus(str, enum.Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"


class BugReport(Base):
    __tablename__ = "bug_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    test_execution_id = Column(
        Integer, ForeignKey("test_executions.id", ondelete="CASCADE"), nullable=False
    )
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    severity = Column(Enum(BugSeverity), default=BugSeverity.MEDIUM, index=True)
    status = Column(Enum(BugStatus), default=BugStatus.OPEN, index=True)
    reproduction_steps = Column(JSON, nullable=True)
    reported_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    test_execution = relationship("TestExecution", back_populates="bug_reports")
    project = relationship("Project", back_populates="bug_reports")
    reporter = relationship("User", back_populates="bug_reports_created", foreign_keys=[reported_by])
    assignee = relationship("User", back_populates="bug_reports_assigned", foreign_keys=[assigned_to])

    __table_args__ = (
        # Single column indexes
        Index("idx_test_execution_id", "test_execution_id"),
        Index("idx_project_id", "project_id"),
        Index("idx_severity", "severity"),
        Index("idx_status", "status"),
        Index("idx_reported_by", "reported_by"),
        Index("idx_assigned_to", "assigned_to"),
        # Composite indexes for filtering
        Index("idx_project_status", "project_id", "status"),
        Index("idx_project_severity", "project_id", "severity", "status"),
        Index("idx_assigned_status", "assigned_to", "status"),
        Index("idx_status_severity", "status", "severity"),
        # Timestamp index for sorting
        Index("idx_created_at", "created_at"),
    )
