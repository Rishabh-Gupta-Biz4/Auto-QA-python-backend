import enum

from sqlalchemy import (
    JSON,
    Boolean,
    Column,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.sql import func

from app.core.database import Base


class TestType(str, enum.Enum):
    FUNCTIONAL = "functional"
    UI = "ui"
    API = "api"
    PERFORMANCE = "performance"
    SECURITY = "security"
    ACCESSIBILITY = "accessibility"


class TestCategory(str, enum.Enum):
    SMOKE = "smoke"
    REGRESSION = "regression"
    INTEGRATION = "integration"
    E2E = "e2e"
    UNIT = "unit"


class Priority(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AutomationLevel(str, enum.Enum):
    MANUAL = "manual"
    SEMI_AUTOMATED = "semi-automated"
    FULLY_AUTOMATED = "fully-automated"


class TestCase(Base):
    __tablename__ = "test_cases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    test_flow_id = Column(Integer, ForeignKey("test_flows.id", ondelete="CASCADE"), nullable=False)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(500), nullable=False)
    description = Column(Text, nullable=False)
    test_type = Column(Enum(TestType), nullable=False, index=True)
    category = Column(Enum(TestCategory), nullable=False, index=True)
    steps = Column(JSON, nullable=False)
    expected_result = Column(Text, nullable=False)
    priority = Column(Enum(Priority), default=Priority.MEDIUM, index=True)
    automation_level = Column(Enum(AutomationLevel), default=AutomationLevel.FULLY_AUTOMATED)
    estimated_duration = Column(Integer, default=30)
    tags = Column(JSON, nullable=True)
    created_by = Column(String(20), default="system")
    is_active = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        Index("idx_test_flow_id", "test_flow_id"),
        Index("idx_project_id", "project_id"),
        Index("idx_test_type", "test_type"),
        Index("idx_category", "category"),
        Index("idx_priority", "priority"),
        Index("idx_active", "is_active"),
    )
