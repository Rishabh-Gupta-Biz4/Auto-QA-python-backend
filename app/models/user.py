import enum

from sqlalchemy import Boolean, Column, DateTime, Enum, Index, Integer, String
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class UserRole(str, enum.Enum):
    admin = "admin"
    qa_lead = "qa_lead"
    qa_engineer = "qa_engineer"
    developer = "developer"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(Enum(UserRole), default=UserRole.qa_engineer, index=True)
    avatar = Column(String(500), nullable=True)
    google_id = Column(String(255), unique=True, nullable=True, index=True)
    profile_picture = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, index=True)
    email_verified = Column(Boolean, default=False)
    last_login = Column(DateTime, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    projects = relationship("Project", back_populates="creator", foreign_keys="Project.created_by")
    test_flows = relationship("TestFlow", back_populates="creator", foreign_keys="TestFlow.created_by")
    test_executions = relationship("TestExecution", back_populates="executor", foreign_keys="TestExecution.executed_by")
    bug_reports_created = relationship("BugReport", back_populates="reporter", foreign_keys="BugReport.reported_by")
    bug_reports_assigned = relationship("BugReport", back_populates="assignee", foreign_keys="BugReport.assigned_to")
    test_reports = relationship("TestReport", back_populates="generator", foreign_keys="TestReport.generated_by")
    audit_logs = relationship("AuditLog", back_populates="user", foreign_keys="AuditLog.user_id")

    __table_args__ = (
        Index("idx_email", "email"),
        Index("idx_role", "role"),
        Index("idx_active", "is_active"),
        Index("idx_google_id", "google_id"),
    )
