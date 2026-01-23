# Alembic Database Migration Guide

## Overview

This project uses **Alembic** for database schema version control and migrations. Alembic tracks changes to your database schema over time and allows you to apply or rollback changes in a controlled manner.

## Quick Start

### 1. Check Current Migration Status

```bash
alembic current
```

### 2. View Migration History

```bash
alembic history --verbose
```

### 3. Apply Migrations

```bash
# Apply all pending migrations
alembic upgrade head

# Apply one migration at a time
alembic upgrade +1
```

### 4. Rollback Migrations

```bash
# Rollback one migration
alembic downgrade -1

# Rollback to a specific revision
alembic downgrade <revision_id>

# Rollback all migrations
alembic downgrade base
```

## Creating New Migrations

### Automatic Migration Generation (Recommended)

When you modify your SQLAlchemy models, Alembic can automatically detect changes:

```bash
# Create a new migration with auto-detected changes
alembic revision --autogenerate -m "Add user avatar field"
```

### Manual Migration Creation

For complex changes or data migrations:

```bash
alembic revision -m "Custom migration description"
```

Then edit the generated file in `alembic/versions/` to add your custom logic.

## Using the Helper Script

We've provided a convenient helper script for common operations:

```bash
# Apply all migrations
python scripts/migrate.py upgrade

# Rollback one migration
python scripts/migrate.py downgrade

# Check current version
python scripts/migrate.py current

# View history
python scripts/migrate.py history

# Create new migration
python scripts/migrate.py create "Add new field to users"
```

## Best Practices

### 1. Always Review Auto-Generated Migrations

Alembic's autogenerate is smart but not perfect. Always review the generated migration file before applying it:

```python
# Check the file in alembic/versions/
# Verify upgrade() and downgrade() functions
```

### 2. Test Migrations Locally First

```bash
# Apply migration
alembic upgrade head

# Test your application

# If issues, rollback
alembic downgrade -1
```

### 3. Keep Migrations Small and Focused

- One logical change per migration
- Clear, descriptive messages
- Example: "Add email_verified field to users"

### 4. Always Provide Downgrade Logic

Every migration should have both `upgrade()` and `downgrade()`:

```python
def upgrade() -> None:
    op.add_column('users', sa.Column('new_field', sa.String(255)))

def downgrade() -> None:
    op.drop_column('users', 'new_field')
```

### 5. Handle Data Migrations Carefully

For migrations that modify data:

```python
from alembic import op
import sqlalchemy as sa

def upgrade() -> None:
    # First add column as nullable
    op.add_column('users', sa.Column('status', sa.String(50), nullable=True))

    # Populate data
    connection = op.get_bind()
    connection.execute(
        sa.text("UPDATE users SET status = 'active' WHERE is_active = 1")
    )

    # Make column non-nullable
    op.alter_column('users', 'status', nullable=False)
```

## Common Scenarios

### Adding a New Model

1. Create the model in `app/models/`
2. Import it in `app/models/__init__.py`
3. Generate migration:
   ```bash
   alembic revision --autogenerate -m "Add new_model table"
   ```
4. Review and apply:
   ```bash
   alembic upgrade head
   ```

### Adding Indexes

1. Add index to your model:
   ```python
   __table_args__ = (
       Index('idx_email_verified', 'email', 'email_verified'),
   )
   ```
2. Generate migration:
   ```bash
   alembic revision --autogenerate -m "Add email_verified index"
   ```

### Modifying Column Types

```python
def upgrade() -> None:
    op.alter_column('users', 'age',
                   existing_type=sa.Integer(),
                   type_=sa.SmallInteger())

def downgrade() -> None:
    op.alter_column('users', 'age',
                   existing_type=sa.SmallInteger(),
                   type_=sa.Integer())
```

### Adding Foreign Keys

```python
def upgrade() -> None:
    op.add_column('orders', sa.Column('user_id', sa.Integer()))
    op.create_foreign_key(
        'fk_orders_user_id', 'orders', 'users',
        ['user_id'], ['id']
    )

def downgrade() -> None:
    op.drop_constraint('fk_orders_user_id', 'orders', type_='foreignkey')
    op.drop_column('orders', 'user_id')
```

## Troubleshooting

### Migration Conflicts

If multiple developers create migrations simultaneously:

```bash
# Merge branches and regenerate
alembic revision --autogenerate -m "Merge changes"
```

### Reset Migrations (Development Only)

⚠️ **WARNING**: This will delete all data!

```bash
# Drop all tables
alembic downgrade base

# Reapply migrations
alembic upgrade head
```

### Check for Pending Migrations

```bash
alembic current
alembic heads
```

If `current` doesn't match `heads`, you have pending migrations.

## Deployment Workflow

### Development

```bash
# Make model changes
# Generate migration
alembic revision --autogenerate -m "Description"
# Review migration file
# Test locally
alembic upgrade head
# Commit migration file
git add alembic/versions/*.py
git commit -m "Add migration: Description"
```

### Production

```bash
# Pull latest code
git pull origin main

# Backup database first!
# Apply migrations
alembic upgrade head

# Restart application
```

## Configuration Files

- **alembic.ini** - Main configuration file
- **alembic/env.py** - Environment setup (connects to your models)
- **alembic/versions/** - Migration scripts directory

## Integration with Application

The application automatically applies migrations on startup in development mode. For production, migrations should be run as part of the deployment process.

### Update main.py (if needed):

```python
from alembic import command
from alembic.config import Config

async def run_migrations():
    alembic_cfg = Config("alembic.ini")
    command.upgrade(alembic_cfg, "head")
```

## Additional Resources

- [Alembic Documentation](https://alembic.sqlalchemy.org/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Migration Patterns](https://alembic.sqlalchemy.org/en/latest/cookbook.html)
