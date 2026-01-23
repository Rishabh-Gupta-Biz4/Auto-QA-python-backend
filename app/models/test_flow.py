from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class TestFlow(Base):
    __tablename__ = "test_flows"

    id = Column(Integer, primary_key=True, autoincrement=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    project = relationship("Project", back_populates="test_flows")
    creator = relationship("User", back_populates="test_flows", foreign_keys=[created_by])
    test_cases = relationship("TestCase", back_populates="test_flow", cascade="all, delete-orphan")

    __table_args__ = (
        # Single column indexes
        Index("idx_project_id", "project_id"),
        Index("idx_created_by", "created_by"),
        Index("idx_active", "is_active"),
        # Composite indexes for filtering
        Index("idx_project_active", "project_id", "is_active"),
        Index("idx_created_by_active", "created_by", "is_active"),
        # Timestamp index
        Index("idx_created_at", "created_at"),
    )
