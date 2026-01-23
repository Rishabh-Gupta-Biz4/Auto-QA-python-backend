import enum

from sqlalchemy import JSON, Column, DateTime, Enum, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class ProjectEnvironment(str, enum.Enum):
    development = "development"
    staging = "staging"
    production = "production"


class ProjectStatus(str, enum.Enum):
    active = "active"
    inactive = "inactive"
    archived = "archived"


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    base_url = Column(String(500), nullable=False)
    login_credentials = Column(JSON, nullable=False)
    environment = Column(Enum(ProjectEnvironment), default=ProjectEnvironment.development)
    status = Column(Enum(ProjectStatus), default=ProjectStatus.active, index=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    team_members = Column(JSON, nullable=True)
    settings = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    creator = relationship("User", back_populates="projects", foreign_keys=[created_by])
    test_flows = relationship("TestFlow", back_populates="project", cascade="all, delete-orphan")
    test_cases = relationship("TestCase", back_populates="project", cascade="all, delete-orphan")
    bug_reports = relationship("BugReport", back_populates="project", cascade="all, delete-orphan")
    test_reports = relationship("TestReport", back_populates="project", cascade="all, delete-orphan")

    __table_args__ = (
        # Single column indexes
        Index("idx_created_by", "created_by"),
        Index("idx_status", "status"),
        Index("idx_environment", "environment"),
        # Composite indexes
        Index("idx_created_by_status", "created_by", "status"),
        Index("idx_status_environment", "status", "environment"),
        # Timestamp index
        Index("idx_created_at", "created_at"),
    )
