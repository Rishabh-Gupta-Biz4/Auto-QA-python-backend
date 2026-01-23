#!/usr/bin/env python3
"""
Database migration helper script.
Provides convenient commands for common Alembic operations.
"""

import sys
import subprocess
from pathlib import Path


def run_command(cmd: list[str]) -> int:
    """Run a command and return the exit code."""
    try:
        result = subprocess.run(cmd, check=False)
        return result.returncode
    except Exception as e:
        print(f"Error running command: {e}")
        return 1


def main():
    if len(sys.argv) < 2:
        print("Usage: python scripts/migrate.py <command>")
        print("\nAvailable commands:")
        print("  upgrade       - Apply all pending migrations")
        print("  downgrade     - Rollback one migration")
        print("  current       - Show current migration revision")
        print("  history       - Show migration history")
        print("  heads         - Show head revisions")
        print("  create <msg>  - Create a new migration")
        sys.exit(1)

    command = sys.argv[1]
    project_root = Path(__file__).parent.parent

    if command == "upgrade":
        return run_command(["alembic", "upgrade", "head"])
    elif command == "downgrade":
        return run_command(["alembic", "downgrade", "-1"])
    elif command == "current":
        return run_command(["alembic", "current"])
    elif command == "history":
        return run_command(["alembic", "history", "--verbose"])
    elif command == "heads":
        return run_command(["alembic", "heads"])
    elif command == "create":
        if len(sys.argv) < 3:
            print("Error: Please provide a migration message")
            print("Usage: python scripts/migrate.py create <message>")
            sys.exit(1)
        message = " ".join(sys.argv[2:])
        return run_command(["alembic", "revision", "--autogenerate", "-m", message])
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    sys.exit(main())
