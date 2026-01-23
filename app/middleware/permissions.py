"""
Permission-based authorization middleware for FastAPI.
Equivalent to Node.js permissions.ts middleware.
"""

import logging
from enum import Enum
from typing import Dict, List

from fastapi import Depends, HTTPException, status

from app.middleware.auth import get_current_user

logger = logging.getLogger(__name__)


class Permission(str, Enum):
    """
    Permission levels for the application.
    Defines granular permissions for different operations.
    """

    # Test Cases permissions
    GENERATE_TEST_CASES = "generate_test_cases"
    SAVE_TEST_CASES = "save_test_cases"
    VIEW_TEST_CASES = "view_test_cases"
    MANAGE_TEST_CASES = "manage_test_cases"
    DELETE_TEST_CASES = "delete_test_cases"

    # Project permissions
    VIEW_PROJECTS = "view_projects"
    MANAGE_PROJECTS = "manage_projects"
    CREATE_PROJECTS = "create_projects"
    DELETE_PROJECTS = "delete_projects"

    # Test Execution permissions
    EXECUTE_TESTS = "execute_tests"
    VIEW_EXECUTIONS = "view_executions"
    MANAGE_EXECUTIONS = "manage_executions"

    # Bug Report permissions
    CREATE_BUG_REPORTS = "create_bug_reports"
    VIEW_BUG_REPORTS = "view_bug_reports"
    MANAGE_BUG_REPORTS = "manage_bug_reports"
    ASSIGN_BUG_REPORTS = "assign_bug_reports"

    # Report permissions
    GENERATE_REPORTS = "generate_reports"
    VIEW_REPORTS = "view_reports"
    EXPORT_REPORTS = "export_reports"

    # User management permissions
    VIEW_USERS = "view_users"
    MANAGE_USERS = "manage_users"

    # Admin permissions
    ADMIN_ACCESS = "admin_access"
    SYSTEM_SETTINGS = "system_settings"


# Role to permissions mapping
ROLE_PERMISSIONS: Dict[str, List[Permission]] = {
    "user": [
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.VIEW_EXECUTIONS,
        Permission.VIEW_BUG_REPORTS,
        Permission.VIEW_REPORTS,
    ],
    "qa_engineer": [
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.MANAGE_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.EXECUTE_TESTS,
        Permission.VIEW_EXECUTIONS,
        Permission.CREATE_BUG_REPORTS,
        Permission.VIEW_BUG_REPORTS,
        Permission.GENERATE_REPORTS,
        Permission.VIEW_REPORTS,
    ],
    "developer": [
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.MANAGE_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.MANAGE_PROJECTS,
        Permission.EXECUTE_TESTS,
        Permission.VIEW_EXECUTIONS,
        Permission.MANAGE_EXECUTIONS,
        Permission.CREATE_BUG_REPORTS,
        Permission.VIEW_BUG_REPORTS,
        Permission.MANAGE_BUG_REPORTS,
        Permission.GENERATE_REPORTS,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
    ],
    "qa_lead": [
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.MANAGE_TEST_CASES,
        Permission.DELETE_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.MANAGE_PROJECTS,
        Permission.CREATE_PROJECTS,
        Permission.EXECUTE_TESTS,
        Permission.VIEW_EXECUTIONS,
        Permission.MANAGE_EXECUTIONS,
        Permission.CREATE_BUG_REPORTS,
        Permission.VIEW_BUG_REPORTS,
        Permission.MANAGE_BUG_REPORTS,
        Permission.ASSIGN_BUG_REPORTS,
        Permission.GENERATE_REPORTS,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_USERS,
    ],
    "premium": [
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.MANAGE_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.MANAGE_PROJECTS,
        Permission.CREATE_PROJECTS,
        Permission.EXECUTE_TESTS,
        Permission.VIEW_EXECUTIONS,
        Permission.CREATE_BUG_REPORTS,
        Permission.VIEW_BUG_REPORTS,
        Permission.GENERATE_REPORTS,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
    ],
    "admin": [
        # Admins have all permissions
        Permission.GENERATE_TEST_CASES,
        Permission.SAVE_TEST_CASES,
        Permission.VIEW_TEST_CASES,
        Permission.MANAGE_TEST_CASES,
        Permission.DELETE_TEST_CASES,
        Permission.VIEW_PROJECTS,
        Permission.MANAGE_PROJECTS,
        Permission.CREATE_PROJECTS,
        Permission.DELETE_PROJECTS,
        Permission.EXECUTE_TESTS,
        Permission.VIEW_EXECUTIONS,
        Permission.MANAGE_EXECUTIONS,
        Permission.CREATE_BUG_REPORTS,
        Permission.VIEW_BUG_REPORTS,
        Permission.MANAGE_BUG_REPORTS,
        Permission.ASSIGN_BUG_REPORTS,
        Permission.GENERATE_REPORTS,
        Permission.VIEW_REPORTS,
        Permission.EXPORT_REPORTS,
        Permission.VIEW_USERS,
        Permission.MANAGE_USERS,
        Permission.ADMIN_ACCESS,
        Permission.SYSTEM_SETTINGS,
    ],
}


def has_permission(user_role: str, required_permission: Permission) -> bool:
    """
    Check if a user role has a specific permission.

    Args:
        user_role: User's role
        required_permission: Permission to check

    Returns:
        True if user has permission, False otherwise
    """
    user_permissions = ROLE_PERMISSIONS.get(user_role, [])
    return required_permission in user_permissions


class PermissionChecker:
    """
    Permission-based authorization dependency.
    Checks if authenticated user has required permission.

    Usage:
        require_test_generation = PermissionChecker(Permission.GENERATE_TEST_CASES)

        @router.post("/generate-tests")
        async def generate_tests(user: dict = Depends(require_test_generation)):
            return {"message": "Generating tests..."}
    """

    def __init__(self, required_permission: Permission):
        """
        Initialize permission checker.

        Args:
            required_permission: Permission required to access the route
        """
        self.required_permission = required_permission

    async def __call__(self, user: dict = Depends(get_current_user)) -> dict:
        """
        Check if user has required permission.

        Args:
            user: User data from authentication

        Returns:
            User data if authorized

        Raises:
            HTTPException: If user doesn't have required permission
        """
        user_role = user.get("role", "user")

        if not has_permission(user_role, self.required_permission):
            logger.warning(
                f"Permission denied: User {user.get('userId')} "
                f"with role '{user_role}' attempted to access route "
                f"requiring permission '{self.required_permission.value}'"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required: {self.required_permission.value}",
            )

        logger.info(
            f"Permission granted: User {user.get('userId')} "
            f"with role '{user_role}' accessing route "
            f"with permission '{self.required_permission.value}'"
        )

        return user


# Convenient permission checker instances for common operations

# Test Case permissions
require_test_generation = PermissionChecker(Permission.GENERATE_TEST_CASES)
require_test_save = PermissionChecker(Permission.SAVE_TEST_CASES)
require_test_view = PermissionChecker(Permission.VIEW_TEST_CASES)
require_test_manage = PermissionChecker(Permission.MANAGE_TEST_CASES)
require_test_delete = PermissionChecker(Permission.DELETE_TEST_CASES)

# Project permissions
require_project_view = PermissionChecker(Permission.VIEW_PROJECTS)
require_project_manage = PermissionChecker(Permission.MANAGE_PROJECTS)
require_project_create = PermissionChecker(Permission.CREATE_PROJECTS)
require_project_delete = PermissionChecker(Permission.DELETE_PROJECTS)

# Execution permissions
require_test_execute = PermissionChecker(Permission.EXECUTE_TESTS)
require_execution_view = PermissionChecker(Permission.VIEW_EXECUTIONS)
require_execution_manage = PermissionChecker(Permission.MANAGE_EXECUTIONS)

# Bug Report permissions
require_bug_create = PermissionChecker(Permission.CREATE_BUG_REPORTS)
require_bug_view = PermissionChecker(Permission.VIEW_BUG_REPORTS)
require_bug_manage = PermissionChecker(Permission.MANAGE_BUG_REPORTS)
require_bug_assign = PermissionChecker(Permission.ASSIGN_BUG_REPORTS)

# Report permissions
require_report_generate = PermissionChecker(Permission.GENERATE_REPORTS)
require_report_view = PermissionChecker(Permission.VIEW_REPORTS)
require_report_export = PermissionChecker(Permission.EXPORT_REPORTS)

# User management permissions
require_user_view = PermissionChecker(Permission.VIEW_USERS)
require_user_manage = PermissionChecker(Permission.MANAGE_USERS)

# Admin permissions
require_admin_access = PermissionChecker(Permission.ADMIN_ACCESS)
require_system_settings = PermissionChecker(Permission.SYSTEM_SETTINGS)


def create_permission_checker(permission: Permission) -> PermissionChecker:
    """
    Factory function to create custom permission checkers.

    Usage:
        require_custom = create_permission_checker(Permission.CUSTOM_PERMISSION)

        @router.get("/custom")
        async def custom_route(user: dict = Depends(require_custom)):
            return {"message": "Custom permission granted"}

    Args:
        permission: Permission to check

    Returns:
        PermissionChecker instance
    """
    return PermissionChecker(permission)
