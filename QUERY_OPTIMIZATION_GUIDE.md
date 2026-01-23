# Query Optimization Guide

## Overview

This guide covers database query optimization strategies, patterns, and best practices for the Auto QA Python backend.

## Table of Contents

1. [Eager Loading](#eager-loading)
2. [Pagination](#pagination)
3. [Query Builder](#query-builder)
4. [Caching](#caching)
5. [N+1 Query Problem](#n1-query-problem)
6. [Bulk Operations](#bulk-operations)
7. [Best Practices](#best-practices)

---

## Eager Loading

### Problem: N+1 Queries

**Bad (N+1 queries):**

```python
# This generates 1 query for test cases + N queries for projects
test_cases = db.query(TestCase).all()
for tc in test_cases:
    print(tc.project.name)  # Each access triggers a new query!
```

**Good (2 queries with selectinload):**

```python
from sqlalchemy.orm import selectinload

# This generates 2 queries total
test_cases = db.query(TestCase).options(
    selectinload(TestCase.project)
).all()
for tc in test_cases:
    print(tc.project.name)  # No additional query!
```

**Best (1 query with joinedload):**

```python
from sqlalchemy.orm import joinedload

# This generates 1 query with JOIN
test_cases = db.query(TestCase).options(
    joinedload(TestCase.project)
).all()
```

### When to Use Each Strategy

**joinedload** - Use for single relationships (one-to-one, many-to-one):

```python
# Loading test case with its project
test_case = db.query(TestCase).options(
    joinedload(TestCase.project),
    joinedload(TestCase.test_flow)
).first()
```

**selectinload** - Use for collections (one-to-many):

```python
# Loading project with all its test cases
project = db.query(Project).options(
    selectinload(Project.test_cases),
    selectinload(Project.test_flows)
).first()
```

### Using Query Utils

```python
from app.core.query_utils import QueryBuilder, EagerLoadStrategy

# Simple eager loading
builder = QueryBuilder(db, TestCase)
test_cases = builder.eager_load("project", "test_flow").all()

# Using predefined strategies
test_cases = builder.eager_load(
    *EagerLoadStrategy.for_test_case_list()
).all()
```

---

## Pagination

### Basic Pagination

```python
from app.core.query_utils import PaginationParams, paginate_query

# Get page 2 with 20 items per page
params = PaginationParams(page=2, page_size=20)
query = db.query(TestCase).filter_by(is_active=True)
result = paginate_query(query, params.page, params.page_size)

# Access results
print(f"Total: {result.total}")
print(f"Page {result.page} of {result.total_pages}")
print(f"Has next: {result.has_next}")
for item in result.items:
    print(item.title)
```

### Using QueryBuilder

```python
from app.core.query_utils import QueryBuilder, PaginationParams

builder = QueryBuilder(db, TestCase)
result = builder.filter_by(is_active=True) \
    .order_by("created_at", "desc") \
    .eager_load("project") \
    .paginate(PaginationParams(page=1, page_size=20))
```

### FastAPI Integration

```python
from fastapi import APIRouter, Depends, Query
from app.core.query_utils import QueryBuilder, PaginationParams

router = APIRouter()

@router.get("/test-cases")
def get_test_cases(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    builder = QueryBuilder(db, TestCase)
    result = builder.filter_by(is_active=True) \
        .order_by("created_at", "desc") \
        .paginate(PaginationParams(page, page_size))

    return result.dict()
```

---

## Query Builder

### Basic Usage

```python
from app.core.query_utils import QueryBuilder

# Create builder
builder = QueryBuilder(db, TestCase)

# Chain filters
test_cases = builder \
    .filter_by(is_active=True) \
    .filter(TestCase.priority == Priority.HIGH) \
    .order_by("created_at", "desc") \
    .all()
```

### Advanced Filtering

```python
from sqlalchemy import and_, or_

# Complex conditions
builder = QueryBuilder(db, TestExecution)
results = builder.filter(
    and_(
        TestExecution.status == ExecutionStatus.FAILED,
        TestExecution.executed_at > datetime.now() - timedelta(days=7)
    )
).order_by("executed_at", "desc").all()
```

### With Eager Loading and Pagination

```python
# Complete example
builder = QueryBuilder(db, BugReport)
result = builder \
    .filter_by(status=BugStatus.OPEN) \
    .filter(BugReport.severity.in_([BugSeverity.HIGH, BugSeverity.CRITICAL])) \
    .eager_load("project", "reporter", "assignee") \
    .order_by("created_at", "desc") \
    .paginate(PaginationParams(page=1, page_size=20))
```

---

## Caching

### Simple Caching

```python
from app.core.cache import cached, cache

# Cache function result for 10 minutes
@cached(ttl=600, key_prefix="user")
def get_user_by_id(db: Session, user_id: int):
    return db.query(User).filter_by(id=user_id).first()

# Use it
user = get_user_by_id(db, 123)  # Queries database
user = get_user_by_id(db, 123)  # Returns from cache
```

### Cache Invalidation

```python
from app.core.cache import invalidate_cache, cache

# Invalidate cache on update
@invalidate_cache(key_prefix="user")
def update_user(db: Session, user_id: int, data: dict):
    user = db.query(User).filter_by(id=user_id).first()
    for key, value in data.items():
        setattr(user, key, value)
    db.commit()
    return user
```

### Manual Cache Control

```python
from app.core.cache import cache

# Set cache manually
cache.set("dashboard_stats", stats_data, ttl=300)

# Get from cache
stats = cache.get("dashboard_stats")

# Delete specific key
cache.delete("dashboard_stats")

# Clear all cache
cache.clear()
```

---

## N+1 Query Problem

### Identifying N+1 Queries

Enable SQL logging to see queries:

```python
# In config.py or database.py
engine = create_engine(
    settings.database_url,
    echo=True  # Enable SQL logging
)
```

### Common N+1 Scenarios

**Scenario 1: Accessing relationships in loops**

```python
# BAD - N+1 queries
projects = db.query(Project).all()
for project in projects:
    print(project.creator.name)  # New query each time!

# GOOD - 2 queries
projects = db.query(Project).options(
    joinedload(Project.creator)
).all()
```

**Scenario 2: Nested relationships**

```python
# BAD - Lots of queries
test_cases = db.query(TestCase).all()
for tc in test_cases:
    print(tc.test_flow.project.name)  # Multiple queries!

# GOOD - Optimized
test_cases = db.query(TestCase).options(
    joinedload(TestCase.test_flow).joinedload(TestFlow.project)
).all()
```

**Scenario 3: Collections**

```python
# BAD - N+1 for collections
projects = db.query(Project).all()
for project in projects:
    for test_case in project.test_cases:  # New query!
        print(test_case.title)

# GOOD - Use selectinload for collections
projects = db.query(Project).options(
    selectinload(Project.test_cases)
).all()
```

---

## Bulk Operations

### Bulk Insert

```python
from app.core.query_utils import bulk_insert_optimized

# Insert 10,000 records efficiently
test_data = [
    {"title": f"Test {i}", "project_id": 1, ...}
    for i in range(10000)
]

count = bulk_insert_optimized(
    db, TestCase, test_data, batch_size=1000
)
print(f"Inserted {count} records")
```

### Bulk Update

```python
# Update multiple records efficiently
db.query(TestCase).filter(
    TestCase.project_id == 1
).update(
    {"is_active": False},
    synchronize_session=False
)
db.commit()
```

### Bulk Delete

```python
# Delete multiple records
db.query(TestExecution).filter(
    TestExecution.executed_at < datetime.now() - timedelta(days=90)
).delete(synchronize_session=False)
db.commit()
```

---

## Best Practices

### 1. Always Use Pagination for Lists

```python
# DON'T do this for large tables
all_test_cases = db.query(TestCase).all()  # Could be millions!

# DO this instead
result = QueryBuilder(db, TestCase).paginate(
    PaginationParams(page=1, page_size=20)
)
```

### 2. Use Appropriate Eager Loading

```python
# For detail views (single record)
test_case = db.query(TestCase).options(
    joinedload(TestCase.project),
    joinedload(TestCase.test_flow),
    selectinload(TestCase.executions)
).filter_by(id=test_case_id).first()

# For list views (multiple records)
test_cases = db.query(TestCase).options(
    joinedload(TestCase.project)  # Only load what's needed
).limit(20).all()
```

### 3. Use Indexes Effectively

```python
# Query uses composite index idx_project_active
test_cases = db.query(TestCase).filter(
    TestCase.project_id == 1,
    TestCase.is_active == True
).all()
```

### 4. Avoid SELECT \*

```python
# BAD - Loads all columns
test_cases = db.query(TestCase).all()

# GOOD - Load only needed columns
test_cases = db.query(
    TestCase.id,
    TestCase.title,
    TestCase.status
).all()
```

### 5. Use Exists for Checking Existence

```python
# BAD - Loads entire record
user = db.query(User).filter_by(email=email).first()
if user:
    # ...

# GOOD - Just checks existence
exists = db.query(
    db.query(User).filter_by(email=email).exists()
).scalar()
if exists:
    # ...
```

### 6. Batch Database Operations

```python
# BAD - Multiple commits
for data in large_dataset:
    record = TestCase(**data)
    db.add(record)
    db.commit()  # Slow!

# GOOD - Single commit
for data in large_dataset:
    record = TestCase(**data)
    db.add(record)
db.commit()  # Fast!
```

### 7. Use Query Builder for Complex Queries

```python
# Readable and maintainable
builder = QueryBuilder(db, TestExecution)
result = builder \
    .filter_by(status=ExecutionStatus.FAILED) \
    .filter(TestExecution.executed_at > start_date) \
    .eager_load("test_case", "executor") \
    .order_by("executed_at", "desc") \
    .paginate(PaginationParams(page=1, page_size=20))
```

### 8. Cache Expensive Queries

```python
@cached(ttl=300, key_prefix="dashboard")
def get_dashboard_stats(db: Session, project_id: int):
    # Expensive aggregation query
    return {
        "total_tests": db.query(TestCase).filter_by(project_id=project_id).count(),
        "passed": db.query(TestExecution).filter_by(
            status=ExecutionStatus.PASSED
        ).count(),
        # ... more stats
    }
```

---

## Performance Monitoring

### Enable Query Logging

```python
import logging

logging.basicConfig()
logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)
```

### Measure Query Performance

```python
import time

start = time.time()
result = db.query(TestCase).all()
print(f"Query took {time.time() - start:.2f} seconds")
```

### Use EXPLAIN

```python
from sqlalchemy import text

# Analyze query execution plan
query = db.query(TestCase).filter_by(project_id=1)
explain = db.execute(text(f"EXPLAIN {query}"))
for row in explain:
    print(row)
```

---

## Common Query Patterns

### Dashboard Statistics

```python
from sqlalchemy import func

def get_project_stats(db: Session, project_id: int):
    return {
        "total_tests": db.query(func.count(TestCase.id))
            .filter_by(project_id=project_id).scalar(),
        "active_tests": db.query(func.count(TestCase.id))
            .filter_by(project_id=project_id, is_active=True).scalar(),
        "test_by_type": db.query(
            TestCase.test_type,
            func.count(TestCase.id)
        ).filter_by(project_id=project_id)
         .group_by(TestCase.test_type).all()
    }
```

### Recent Activity

```python
def get_recent_executions(db: Session, limit: int = 10):
    return db.query(TestExecution).options(
        joinedload(TestExecution.test_case),
        joinedload(TestExecution.executor)
    ).order_by(
        TestExecution.executed_at.desc()
    ).limit(limit).all()
```

### Search with Filters

```python
def search_test_cases(
    db: Session,
    project_id: int,
    search: Optional[str] = None,
    test_type: Optional[TestType] = None,
    priority: Optional[Priority] = None,
    page: int = 1
):
    builder = QueryBuilder(db, TestCase)
    builder = builder.filter_by(project_id=project_id, is_active=True)

    if search:
        builder = builder.filter(TestCase.title.ilike(f"%{search}%"))
    if test_type:
        builder = builder.filter_by(test_type=test_type)
    if priority:
        builder = builder.filter_by(priority=priority)

    return builder.order_by("created_at", "desc").paginate(
        PaginationParams(page=page, page_size=20)
    )
```

---

## Related Documentation

- See `DATABASE_INDEXING_GUIDE.md` for index optimization
- See `ALEMBIC_GUIDE.md` for database migrations
- See `app/core/query_utils.py` for implementation details
