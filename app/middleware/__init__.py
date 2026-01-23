"""Custom middleware for FastAPI application."""

from .auth import (
    RoleChecker,
    create_role_checker,
    get_current_user,
    get_optional_user,
    require_admin,
    require_authenticated,
    require_developer,
    require_qa,
    require_qa_lead,
    verify_token,
)
from .error_handler import ErrorHandlerMiddleware
from .logging import LoggingMiddleware
from .permissions import (
    Permission,
    PermissionChecker,
    create_permission_checker,
    has_permission,
    require_admin_access,
    require_bug_assign,
    require_bug_create,
    require_bug_manage,
    require_bug_view,
    require_execution_manage,
    require_execution_view,
    require_project_create,
    require_project_delete,
    require_project_manage,
    require_project_view,
    require_report_export,
    require_report_generate,
    require_report_view,
    require_system_settings,
    require_test_delete,
    require_test_execute,
    require_test_generation,
    require_test_manage,
    require_test_save,
    require_test_view,
    require_user_manage,
    require_user_view,
)
from .rate_limit import RateLimitMiddleware
from .security import SecurityHeadersMiddleware
from .sql_injection_guard import (
    InputSanitizer,
    SQLInjectionGuardMiddleware,
    XSSGuardMiddleware,
)

__all__ = [
    # Error handling
    "ErrorHandlerMiddleware",
    # Logging
    "LoggingMiddleware",
    # Rate limiting
    "RateLimitMiddleware",
    # Security headers
    "SecurityHeadersMiddleware",
    # SQL injection and XSS protection
    "SQLInjectionGuardMiddleware",
    "XSSGuardMiddleware",
    "InputSanitizer",
    # Authentication
    "get_current_user",
    "get_optional_user",
    "verify_token",
    "RoleChecker",
    "create_role_checker",
    "require_admin",
    "require_qa_lead",
    "require_qa",
    "require_developer",
    "require_authenticated",
    # Permissions
    "Permission",
    "PermissionChecker",
    "has_permission",
    "create_permission_checker",
    "require_test_generation",
    "require_test_save",
    "require_test_view",
    "require_test_manage",
    "require_test_delete",
    "require_project_view",
    "require_project_manage",
    "require_project_create",
    "require_project_delete",
    "require_test_execute",
    "require_execution_view",
    "require_execution_manage",
    "require_bug_create",
    "require_bug_view",
    "require_bug_manage",
    "require_bug_assign",
    "require_report_generate",
    "require_report_view",
    "require_report_export",
    "require_user_view",
    "require_user_manage",
    "require_admin_access",
    "require_system_settings",
]
