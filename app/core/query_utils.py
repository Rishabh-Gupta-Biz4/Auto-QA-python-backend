"""
Query optimization utilities for efficient database operations.
Includes pagination, eager loading, and query builder helpers.
"""

from typing import Any, Generic, List, Optional, Type, TypeVar

from sqlalchemy import asc, desc, func
from sqlalchemy.orm import Query, Session, joinedload, selectinload

from app.core.database import Base

T = TypeVar("T", bound=Base)


class PaginationParams:
    """Pagination parameters for queries."""

    def __init__(self, page: int = 1, page_size: int = 20, max_page_size: int = 100):
        self.page = max(1, page)
        self.page_size = min(max(1, page_size), max_page_size)

    @property
    def offset(self) -> int:
        """Calculate offset for SQL query."""
        return (self.page - 1) * self.page_size

    @property
    def limit(self) -> int:
        """Get limit for SQL query."""
        return self.page_size


class PaginatedResponse(Generic[T]):
    """Paginated response with metadata."""

    def __init__(
        self,
        items: List[T],
        total: int,
        page: int,
        page_size: int,
    ):
        self.items = items
        self.total = total
        self.page = page
        self.page_size = page_size
        self.total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0
        self.has_next = page < self.total_pages
        self.has_prev = page > 1

    def dict(self) -> dict[str, Any]:
        """Convert to dictionary for JSON serialization."""
        return {
            "items": self.items,
            "total": self.total,
            "page": self.page,
            "page_size": self.page_size,
            "total_pages": self.total_pages,
            "has_next": self.has_next,
            "has_prev": self.has_prev,
        }


class QueryBuilder(Generic[T]):
    """Advanced query builder with optimization helpers."""

    def __init__(self, session: Session, model: Type[T]):
        self.session = session
        self.model = model
        self.query: Query = session.query(model)

    def filter_by(self, **kwargs: Any) -> "QueryBuilder[T]":
        """Add filter conditions."""
        self.query = self.query.filter_by(**kwargs)
        return self

    def filter(self, *conditions: Any) -> "QueryBuilder[T]":
        """Add filter conditions using SQLAlchemy expressions."""
        self.query = self.query.filter(*conditions)
        return self

    def order_by(self, field: str, direction: str = "asc") -> "QueryBuilder[T]":
        """Add ordering."""
        column = getattr(self.model, field)
        self.query = self.query.order_by(desc(column) if direction == "desc" else asc(column))
        return self

    def eager_load(self, *relationships: str) -> "QueryBuilder[T]":
        """Add eager loading for relationships using joinedload."""
        for rel in relationships:
            self.query = self.query.options(joinedload(getattr(self.model, rel)))
        return self

    def select_in_load(self, *relationships: str) -> "QueryBuilder[T]":
        """Add eager loading using selectinload (better for collections)."""
        for rel in relationships:
            self.query = self.query.options(selectinload(getattr(self.model, rel)))
        return self

    def paginate(self, params: PaginationParams) -> PaginatedResponse[T]:
        """Execute query with pagination."""
        total = self.query.count()
        items = self.query.offset(params.offset).limit(params.limit).all()
        return PaginatedResponse(
            items=items,
            total=total,
            page=params.page,
            page_size=params.page_size,
        )

    def first(self) -> Optional[T]:
        """Get first result."""
        return self.query.first()

    def all(self) -> List[T]:
        """Get all results."""
        return self.query.all()

    def count(self) -> int:
        """Get count of results."""
        return self.query.count()

    def exists(self) -> bool:
        """Check if any results exist."""
        return self.session.query(self.query.exists()).scalar()


def paginate_query(
    query: Query,
    page: int = 1,
    page_size: int = 20,
    max_page_size: int = 100,
) -> PaginatedResponse[Any]:
    """
    Paginate a SQLAlchemy query.

    Args:
        query: SQLAlchemy query object
        page: Page number (1-indexed)
        page_size: Number of items per page
        max_page_size: Maximum allowed page size

    Returns:
        PaginatedResponse with items and metadata
    """
    params = PaginationParams(page, page_size, max_page_size)
    total = query.count()
    items = query.offset(params.offset).limit(params.limit).all()

    return PaginatedResponse(
        items=items,
        total=total,
        page=params.page,
        page_size=params.page_size,
    )


def optimize_query_for_dashboard(query: Query, eager_load_rels: List[str]) -> Query:
    """
    Optimize query for dashboard views with eager loading.

    Args:
        query: Base query
        eager_load_rels: List of relationship names to eager load

    Returns:
        Optimized query
    """
    for rel in eager_load_rels:
        query = query.options(joinedload(rel))
    return query


def get_or_create(
    session: Session,
    model: Type[T],
    defaults: Optional[dict[str, Any]] = None,
    **kwargs: Any,
) -> tuple[T, bool]:
    """
    Get an existing instance or create a new one.

    Args:
        session: Database session
        model: SQLAlchemy model class
        defaults: Default values for creation
        **kwargs: Filter criteria

    Returns:
        Tuple of (instance, created) where created is True if new instance
    """
    instance = session.query(model).filter_by(**kwargs).first()
    if instance:
        return instance, False

    params = dict(kwargs)
    if defaults:
        params.update(defaults)

    instance = model(**params)
    session.add(instance)
    return instance, True


def bulk_insert_optimized(
    session: Session,
    model: Type[T],
    data: List[dict[str, Any]],
    batch_size: int = 1000,
) -> int:
    """
    Optimized bulk insert with batching.

    Args:
        session: Database session
        model: SQLAlchemy model class
        data: List of dictionaries with model data
        batch_size: Number of records per batch

    Returns:
        Number of records inserted
    """
    total_inserted = 0

    for i in range(0, len(data), batch_size):
        batch = data[i : i + batch_size]
        session.bulk_insert_mappings(model, batch)
        total_inserted += len(batch)

    session.commit()
    return total_inserted


def count_by_status(session: Session, model: Type[T], status_field: str = "status") -> dict[str, int]:
    """
    Count records grouped by status.

    Args:
        session: Database session
        model: SQLAlchemy model class
        status_field: Name of the status field

    Returns:
        Dictionary mapping status values to counts
    """
    status_column = getattr(model, status_field)
    results = session.query(status_column, func.count()).group_by(status_column).all()
    return {str(status): count for status, count in results}


class EagerLoadStrategy:
    """Helper class for defining eager loading strategies."""

    @staticmethod
    def for_test_case_list() -> List[str]:
        """Eager load strategy for test case list views."""
        return ["test_flow", "project"]

    @staticmethod
    def for_test_execution_detail() -> List[str]:
        """Eager load strategy for test execution detail views."""
        return ["test_case", "executor", "bug_reports"]

    @staticmethod
    def for_project_dashboard() -> List[str]:
        """Eager load strategy for project dashboard."""
        return ["creator", "test_flows", "test_cases"]

    @staticmethod
    def for_bug_report_list() -> List[str]:
        """Eager load strategy for bug report list."""
        return ["project", "reporter", "assignee", "test_execution"]

    @staticmethod
    def for_user_profile() -> List[str]:
        """Eager load strategy for user profile."""
        return ["projects", "test_executions"]
