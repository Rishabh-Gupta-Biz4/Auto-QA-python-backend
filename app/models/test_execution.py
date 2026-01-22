from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, Index, ForeignKey
from sqlalchemy.sql import func
import enum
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
    test_case_id = Column(Integer, ForeignKey('test_cases.id', ondelete='CASCADE'), nullable=False)
    executed_by = Column(Integer, ForeignKey('users.id'), nullable=False)
    status = Column(Enum(ExecutionStatus), default=ExecutionStatus.PENDING, index=True)
    execution_time = Column(Integer, nullable=True)
    error_message = Column(Text, nullable=True)
    logs = Column(JSON, nullable=True)
    screenshots = Column(JSON, nullable=True)
    executed_at = Column(DateTime, server_default=func.now())
    completed_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    __table_args__ = (
        Index('idx_test_case_id', 'test_case_id'),
        Index('idx_executed_by', 'executed_by'),
        Index('idx_status', 'status'),
    )
