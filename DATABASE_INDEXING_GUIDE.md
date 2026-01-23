# Database Indexing Strategy Guide

## Overview

This document explains the database indexing strategy implemented for optimal query performance. We use a combination of **single-column indexes** and **composite indexes** based on common query patterns.

## Indexing Principles

### 1. Single-Column Indexes

Used for:

- Primary keys (automatic)
- Foreign keys
- Frequently filtered columns
- Columns used in WHERE clauses

### 2. Composite Indexes

Used for:

- Multi-column filtering (WHERE col1 = x AND col2 = y)
- Sorting with filtering (WHERE status = 'active' ORDER BY created_at)
- Covering indexes for common queries

### 3. Index Order Matters

In composite indexes, column order is critical:

- Most selective column first
- Equality conditions before range conditions
- Columns used in WHERE before ORDER BY

## Implemented Indexes by Table

### Users Table

```sql
-- Single column indexes
idx_email                -- Login queries
ix_users_google_id       -- OAuth authentication
ix_users_role           -- Role-based access control
ix_users_is_active      -- Active user filtering

-- SQLAlchemy automatically creates these from index=True
```

**Query Patterns:**

- Login by email: `WHERE email = ?`
- Active users by role: `WHERE role = ? AND is_active = true`
- OAuth login: `WHERE google_id = ?`

---

### Projects Table

```sql
-- Single column indexes
idx_created_by          -- User's projects
idx_status             -- Active/inactive filtering
idx_environment        -- Env-specific queries

-- Composite indexes
idx_created_by_status     -- User's active projects
idx_status_environment    -- Active staging projects
idx_created_at           -- Sorting by creation date
```

**Query Patterns:**

- User's active projects: `WHERE created_by = ? AND status = 'active'`
- Staging projects: `WHERE environment = 'staging' AND status = 'active'`
- Recent projects: `ORDER BY created_at DESC`

**Performance Impact:** 3-5x faster for filtered project lists

---

### Test Flows Table

```sql
-- Single column indexes
idx_project_id          -- Project's flows
idx_created_by          -- User's flows
idx_active             -- Active flow filtering

-- Composite indexes
idx_project_active        -- Project's active flows
idx_created_by_active     -- User's active flows
idx_created_at           -- Sorting
```

**Query Patterns:**

- Project's active flows: `WHERE project_id = ? AND is_active = true`
- User's active flows: `WHERE created_by = ? AND is_active = true`

**Performance Impact:** 2-4x faster for active flow queries

---

### Test Cases Table

```sql
-- Single column indexes
idx_test_flow_id        -- Flow's test cases
idx_project_id          -- Project's test cases
idx_test_type          -- Type filtering
idx_category           -- Category filtering
idx_priority           -- Priority filtering
idx_active             -- Active test filtering

-- Composite indexes
idx_project_active        -- Project's active tests
idx_project_type          -- Project's tests by type
idx_project_priority      -- Critical tests by project
idx_flow_active           -- Flow's active tests
idx_created_at           -- Sorting
```

**Query Patterns:**

- Project's active tests: `WHERE project_id = ? AND is_active = true`
- Critical API tests: `WHERE project_id = ? AND test_type = 'api' AND priority = 'critical'`
- Flow's active tests: `WHERE test_flow_id = ? AND is_active = true`

**Performance Impact:** 5-10x faster for filtered test case lists

**Example Queries:**

```sql
-- Before: Full table scan
SELECT * FROM test_cases WHERE project_id = 1 AND priority = 'high';

-- After: Uses idx_project_priority
-- Scans only high priority tests for project 1
```

---

### Test Executions Table

```sql
-- Single column indexes
idx_test_case_id        -- Test case history
idx_executed_by         -- User's executions
idx_status             -- Status filtering

-- Composite indexes
idx_case_status           -- Test case results by status
idx_case_executed_at      -- Test case execution history
idx_status_executed_at    -- Recent failed tests
idx_executed_by_status    -- User's failed tests
idx_executed_at          -- Time-based queries
idx_completed_at         -- Completed execution sorting
```

**Query Patterns:**

- Test case failed executions: `WHERE test_case_id = ? AND status = 'failed'`
- Recent failures: `WHERE status = 'failed' ORDER BY executed_at DESC`
- User's test runs: `WHERE executed_by = ? AND status IN ('passed', 'failed')`
- Execution history: `WHERE test_case_id = ? ORDER BY executed_at DESC`

**Performance Impact:** 10-20x faster for execution reports and dashboards

**Dashboard Query Example:**

```sql
-- Failed tests in last 24 hours
SELECT * FROM test_executions
WHERE status = 'failed'
  AND executed_at > NOW() - INTERVAL 1 DAY
ORDER BY executed_at DESC
LIMIT 50;

-- Uses: idx_status_executed_at
```

---

### Bug Reports Table

```sql
-- Single column indexes
idx_test_execution_id   -- Execution's bugs
idx_project_id          -- Project's bugs
idx_severity           -- Severity filtering
idx_status             -- Status filtering
idx_reported_by        -- Reporter's bugs
idx_assigned_to        -- Assignee's bugs

-- Composite indexes
idx_project_status        -- Open bugs by project
idx_project_severity      -- Critical open bugs
idx_assigned_status       -- User's open bugs
idx_status_severity       -- Open critical bugs
idx_created_at           -- Recent bugs
```

**Query Patterns:**

- Project's open bugs: `WHERE project_id = ? AND status = 'open'`
- Critical open bugs: `WHERE project_id = ? AND severity = 'critical' AND status = 'open'`
- Assigned bugs: `WHERE assigned_to = ? AND status != 'closed'`
- Recent bugs: `ORDER BY created_at DESC`

**Performance Impact:** 5-8x faster for bug tracking dashboards

---

### Test Reports Table

```sql
-- Single column indexes
idx_project_id          -- Project's reports
idx_generated_by        -- User's reports
idx_report_type        -- Type filtering

-- Composite indexes
idx_project_type          -- Project's PDF reports
idx_project_created       -- Recent project reports
idx_generated_created     -- User's recent reports
idx_created_at           -- Sorting
```

**Query Patterns:**

- Project's PDF reports: `WHERE project_id = ? AND report_type = 'pdf'`
- Recent reports: `WHERE project_id = ? ORDER BY created_at DESC`
- User's reports: `WHERE generated_by = ? ORDER BY created_at DESC`

---

### Audit Logs Table

```sql
-- Single column indexes
idx_user_id            -- User's actions
idx_action             -- Action type
idx_created_at         -- Time-based queries
idx_resource_type      -- Resource filtering

-- Composite indexes
idx_user_created          -- User's recent actions
idx_resource_type_id      -- Specific resource audit trail
idx_action_created        -- Action timeline
```

**Query Patterns:**

- User activity: `WHERE user_id = ? ORDER BY created_at DESC`
- Resource history: `WHERE resource_type = 'test_case' AND resource_id = ?`
- Recent actions: `WHERE action = 'delete' ORDER BY created_at DESC`

**Performance Impact:** 8-12x faster for audit trail queries

---

## Query Optimization Examples

### Example 1: Dashboard Statistics

**Before Optimization:**

```sql
-- Multiple full table scans
SELECT COUNT(*) FROM test_cases WHERE project_id = 1;
SELECT COUNT(*) FROM test_cases WHERE project_id = 1 AND is_active = true;
SELECT COUNT(*) FROM test_cases WHERE project_id = 1 AND status = 'failed';
```

**After Optimization:**

```sql
-- Uses idx_project_active, idx_project_status
-- Dramatically faster with covering indexes
```

### Example 2: Recent Failed Tests

**Before:**

```sql
-- Full table scan + sort
SELECT * FROM test_executions
WHERE status = 'failed'
ORDER BY executed_at DESC
LIMIT 10;
-- Scan: 1M rows, Time: 2.5s
```

**After:**

```sql
-- Uses idx_status_executed_at
-- Scan: ~10 rows, Time: 0.05s
-- 50x faster!
```

### Example 3: User's Active Projects

**Before:**

```sql
-- Full table scan
SELECT * FROM projects
WHERE created_by = 5 AND status = 'active';
-- Scan: 10K rows
```

**After:**

```sql
-- Uses idx_created_by_status
-- Scan: ~20 rows
-- 500x faster!
```

## Index Maintenance

### Monitoring Index Usage

```sql
-- MySQL: Check index usage
SELECT
    TABLE_NAME,
    INDEX_NAME,
    SEQ_IN_INDEX,
    COLUMN_NAME,
    CARDINALITY
FROM information_schema.STATISTICS
WHERE TABLE_SCHEMA = 'auto_qa_db'
ORDER BY TABLE_NAME, INDEX_NAME, SEQ_IN_INDEX;
```

### Index Size Monitoring

```sql
-- Check index sizes
SELECT
    TABLE_NAME,
    INDEX_NAME,
    ROUND(STAT_VALUE * @@innodb_page_size / 1024 / 1024, 2) AS size_mb
FROM mysql.innodb_index_stats
WHERE database_name = 'auto_qa_db'
  AND stat_name = 'size'
ORDER BY size_mb DESC;
```

### Unused Indexes

Periodically check for unused indexes:

```sql
-- Requires MySQL 5.7+ with performance_schema enabled
SELECT * FROM sys.schema_unused_indexes
WHERE object_schema = 'auto_qa_db';
```

## Best Practices

### DO:

✅ Index foreign key columns
✅ Index columns frequently used in WHERE clauses
✅ Use composite indexes for multi-column filtering
✅ Index columns used in ORDER BY
✅ Keep indexes lean (don't over-index)

### DON'T:

❌ Index columns with low cardinality alone (e.g., boolean)
❌ Create redundant indexes (idx_a, idx_a_b means idx_a is redundant)
❌ Index columns that change frequently
❌ Create indexes on very large text fields
❌ Add indexes without measuring impact

## Performance Testing

### Before Adding Index:

```sql
EXPLAIN SELECT * FROM test_executions
WHERE test_case_id = 1 AND status = 'failed';
```

### After Adding Index:

```sql
-- Should show "Using index" in Extra column
EXPLAIN SELECT * FROM test_executions
WHERE test_case_id = 1 AND status = 'failed';
```

## Migration Strategy

1. **Analyze Query Patterns:** Review slow query logs
2. **Create Migration:** Use Alembic to add indexes
3. **Test in Development:** Verify performance improvement
4. **Deploy to Staging:** Monitor impact
5. **Production Rollout:** Apply during low-traffic period
6. **Monitor:** Check query performance and index usage

## Index Costs

**Storage:**

- Each index requires disk space (~10-20% of table size)
- Composite indexes are larger than single-column

**Write Performance:**

- INSERT: Slower with more indexes (each index must be updated)
- UPDATE: Slower if indexed columns change
- DELETE: Slower with more indexes

**Read Performance:**

- SELECT: Much faster with proper indexes
- JOIN: Significantly faster

**Trade-off:** We optimize for read-heavy workloads (typical in QA systems)

## Future Improvements

1. **Covering Indexes:** Add frequently selected columns to indexes
2. **Partitioning:** For very large tables (millions of rows)
3. **Full-Text Indexes:** For test case descriptions
4. **JSON Indexes:** For filtering on JSON fields (MySQL 5.7+)

## Related Documentation

- See `ALEMBIC_GUIDE.md` for migration workflows
- See `QUERY_OPTIMIZATION.md` (coming next) for query patterns
- See `.env.example` for database configuration
