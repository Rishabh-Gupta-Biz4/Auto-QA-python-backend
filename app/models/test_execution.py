import enum

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, Index, Integer, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class ExecutionStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"


class TestExecution(Base):
    __tablename__ = "test_executions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    test_case_id = Column(Integer, ForeignKey("test_cases.id", ondelete="CASCADE"), nullable=False)
    executed_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(Enum(ExecutionStatus), default=ExecutionStatus.PENDING, index=True)
    execution_time = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    logs = Column(JSON, nullable=True)
    screenshots = Column(JSON, nullable=True)
    executed_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    test_case = relationship("TestCase", back_populates="executions")
    executor = relationship("User", back_populates="test_executions", foreign_keys=[executed_by])
    bug_reports = relationship("BugReport", back_populates="test_execution", cascade="all, delete-orphan")

    __table_args__ = (
        # Single column indexes
        Index("idx_test_case_id", "test_case_id"),
        Index("idx_executed_by", "executed_by"),
        Index("idx_status", "status"),
        # Composite indexes for filtering and sorting
        Index("idx_case_status", "test_case_id", "status"),
        Index("idx_case_executed_at", "test_case_id", "executed_at"),
        Index("idx_status_executed_at", "status", "executed_at"),
        Index("idx_executed_by_status", "executed_by", "status"),
        # Timestamp indexes for reporting
        Index("idx_executed_at", "executed_at"),
        Index("idx_completed_at", "completed_at"),
    )
