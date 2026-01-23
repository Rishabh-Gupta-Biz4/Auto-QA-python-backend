from sqlalchemy import JSON, Column, DateTime, ForeignKey, Index, Integer, String, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.core.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    action = Column(String(255), nullable=False, index=True)
    resource_type = Column(String(100), nullable=False)
    resource_id = Column(Integer, nullable=True)
    details = Column(JSON, nullable=True)
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(Text, nullable=True)
    created_at = Column(DateTime, server_default=func.now(), index=True)

    # Relationships
    user = relationship("User", back_populates="audit_logs", foreign_keys=[user_id])

    __table_args__ = (
        # Single column indexes
        Index("idx_user_id", "user_id"),
        Index("idx_action", "action"),
        Index("idx_created_at", "created_at"),
        Index("idx_resource_type", "resource_type"),
        # Composite indexes for common audit queries
        Index("idx_user_created", "user_id", "created_at"),
        Index("idx_resource_type_id", "resource_type", "resource_id"),
        Index("idx_action_created", "action", "created_at"),
    )
