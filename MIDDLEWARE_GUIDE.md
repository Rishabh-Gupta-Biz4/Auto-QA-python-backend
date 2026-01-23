# FastAPI Middleware Guide

## Overview

This guide explains the middleware architecture for the Auto QA Python backend, equivalent to the Node.js Express middleware structure.

## Available Middleware

### 1. Authentication Middleware (`auth.py`)

**Purpose:** JWT token verification and user authentication

#### Dependencies (Decorators)

```python
from app.middleware import get_current_user, get_optional_user, require_admin

# Require authentication
@router.get("/profile")
async def get_profile(user: dict = Depends(get_current_user)):
    return {"user_id": user["userId"], "email": user["email"]}

# Optional authentication
@router.get("/public-or-private")
async def mixed_route(user: Optional[dict] = Depends(get_optional_user)):
    if user:
        return {"message": f"Hello {user['email']}"}
    return {"message": "Hello guest"}
```

#### Role-Based Authorization

```python
from app.middleware import require_admin, require_qa_lead, require_qa

# Admin only
@router.delete("/users/{user_id}")
async def delete_user(user_id: int, user: dict = Depends(require_admin)):
    return {"message": "User deleted"}

# QA Lead or Admin
@router.post("/projects")
async def create_project(data: dict, user: dict = Depends(require_qa_lead)):
    return {"message": "Project created"}

# Any QA role (qa_engineer, qa_lead, admin)
@router.get("/test-cases")
async def list_tests(user: dict = Depends(require_qa)):
    return {"tests": []}
```

#### Custom Role Checker

```python
from app.middleware import create_role_checker

# Create custom role checker
require_premium = create_role_checker("admin", "premium", "qa_lead")

@router.get("/premium-feature")
async def premium_feature(user: dict = Depends(require_premium)):
    return {"message": "Premium access granted"}
```

---

### 2. Permission Middleware (`permissions.py`)

**Purpose:** Granular permission-based authorization

#### Using Permission Checkers

```python
from app.middleware import (
    require_test_generation,
    require_test_manage,
    require_project_create,
    require_bug_assign,
)

# Test generation permission
@router.post("/generate-tests")
async def generate_tests(user: dict = Depends(require_test_generation)):
    return {"message": "Generating tests..."}

# Test management permission
@router.put("/test-cases/{test_id}")
async def update_test(test_id: int, user: dict = Depends(require_test_manage)):
    return {"message": "Test updated"}

# Project creation permission
@router.post("/projects")
async def create_project(user: dict = Depends(require_project_create)):
    return {"message": "Project created"}

# Bug assignment permission
@router.put("/bugs/{bug_id}/assign")
async def assign_bug(bug_id: int, user: dict = Depends(require_bug_assign)):
    return {"message": "Bug assigned"}
```

#### Available Permissions

```python
from app.middleware import Permission

# Test Case Permissions
Permission.GENERATE_TEST_CASES
Permission.SAVE_TEST_CASES
Permission.VIEW_TEST_CASES
Permission.MANAGE_TEST_CASES
Permission.DELETE_TEST_CASES

# Project Permissions
Permission.VIEW_PROJECTS
Permission.MANAGE_PROJECTS
Permission.CREATE_PROJECTS
Permission.DELETE_PROJECTS

# Execution Permissions
Permission.EXECUTE_TESTS
Permission.VIEW_EXECUTIONS
Permission.MANAGE_EXECUTIONS

# Bug Report Permissions
Permission.CREATE_BUG_REPORTS
Permission.VIEW_BUG_REPORTS
Permission.MANAGE_BUG_REPORTS
Permission.ASSIGN_BUG_REPORTS

# Report Permissions
Permission.GENERATE_REPORTS
Permission.VIEW_REPORTS
Permission.EXPORT_REPORTS

# Admin Permissions
Permission.ADMIN_ACCESS
Permission.SYSTEM_SETTINGS
```

#### Custom Permission Checker

```python
from app.middleware import Permission, create_permission_checker

# Create custom permission checker
require_custom = create_permission_checker(Permission.GENERATE_REPORTS)

@router.post("/reports/generate")
async def generate_report(user: dict = Depends(require_custom)):
    return {"message": "Generating report..."}
```

---

### 3. SQL Injection Guard Middleware (`sql_injection_guard.py`)

**Purpose:** Detect and block SQL injection and XSS attacks

#### Application-Level Middleware

```python
from app.middleware import SQLInjectionGuardMiddleware, XSSGuardMiddleware

# Add to main.py
app.add_middleware(
    SQLInjectionGuardMiddleware,
    strict_mode=True,
    check_query=True,
    check_body=True,
    skip_fields={"password", "token"},
    log_attempts=True,
)

app.add_middleware(
    XSSGuardMiddleware,
    strict_mode=True,
    check_query=True,
    check_body=True,
    log_attempts=True,
)
```

#### Manual Input Validation

```python
from app.middleware import InputSanitizer

def validate_input(user_input: str):
    if InputSanitizer.detect_sql_injection(user_input):
        raise HTTPException(400, "Invalid input detected")

    if InputSanitizer.detect_xss(user_input):
        raise HTTPException(400, "Invalid input detected")

    return user_input
```

---

### 4. Rate Limiting Middleware (`rate_limit.py`)

**Purpose:** Prevent abuse by limiting request rates

#### Configuration

```python
from app.middleware import RateLimitMiddleware

# Add to main.py
app.add_middleware(
    RateLimitMiddleware,
    calls=100,  # Max 100 requests
    period=60,  # Per 60 seconds
)
```

#### Response Headers

Rate limit information is included in response headers:

- `X-RateLimit-Limit`: Maximum requests allowed
- `X-RateLimit-Remaining`: Remaining requests
- `X-RateLimit-Reset`: Timestamp when limit resets

---

### 5. Error Handler Middleware (`error_handler.py`)

**Purpose:** Global exception handling

#### Automatic Error Handling

```python
from app.middleware import ErrorHandlerMiddleware

# Add to main.py
app.add_middleware(ErrorHandlerMiddleware)
```

Handles:

- `SQLAlchemyError` → 500 Internal Server Error
- `ValueError` → 400 Bad Request
- `Exception` → 500 Internal Server Error

---

### 6. Security Headers Middleware (`security.py`)

**Purpose:** Add security headers to all responses

#### Configuration

```python
from app.middleware import SecurityHeadersMiddleware

# Add to main.py
app.add_middleware(SecurityHeadersMiddleware)
```

Adds headers:

- `X-Content-Type-Options: nosniff`
- `X-Frame-Options: DENY`
- `X-XSS-Protection: 1; mode=block`
- `Strict-Transport-Security`
- `Content-Security-Policy`
- `Referrer-Policy`
- `Permissions-Policy`

---

## Complete Example: main.py

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.middleware import (
    ErrorHandlerMiddleware,
    LoggingMiddleware,
    RateLimitMiddleware,
    SecurityHeadersMiddleware,
    SQLInjectionGuardMiddleware,
    XSSGuardMiddleware,
)

app = FastAPI(title="Auto QA API")

# 1. CORS (should be first)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Security Headers
app.add_middleware(SecurityHeadersMiddleware)

# 3. GZip Compression
app.add_middleware(GZipMiddleware, minimum_size=1000)

# 4. SQL Injection Guard
app.add_middleware(
    SQLInjectionGuardMiddleware,
    strict_mode=True,
    check_query=True,
    check_body=True,
    skip_fields={"password", "token", "refreshToken"},
)

# 5. XSS Guard
app.add_middleware(
    XSSGuardMiddleware,
    strict_mode=True,
    check_query=True,
    check_body=True,
)

# 6. Rate Limiting
app.add_middleware(
    RateLimitMiddleware,
    calls=100,
    period=60,
)

# 7. Logging
app.add_middleware(LoggingMiddleware)

# 8. Error Handler (should be last)
app.add_middleware(ErrorHandlerMiddleware)
```

---

## Route Examples

### Protected Route with Authentication

```python
from fastapi import APIRouter, Depends
from app.middleware import get_current_user

router = APIRouter(prefix="/api/v1/profile")

@router.get("/")
async def get_profile(user: dict = Depends(get_current_user)):
    """Get user profile - requires authentication"""
    return {
        "user_id": user["userId"],
        "email": user["email"],
        "role": user["role"],
    }
```

### Protected Route with Role Check

```python
from fastapi import APIRouter, Depends
from app.middleware import require_admin

router = APIRouter(prefix="/api/v1/admin")

@router.get("/users")
async def list_users(user: dict = Depends(require_admin)):
    """List all users - admin only"""
    return {"users": []}
```

### Protected Route with Permission Check

```python
from fastapi import APIRouter, Depends
from app.middleware import require_test_manage

router = APIRouter(prefix="/api/v1/test-cases")

@router.put("/{test_id}")
async def update_test(
    test_id: int,
    data: dict,
    user: dict = Depends(require_test_manage)
):
    """Update test case - requires MANAGE_TEST_CASES permission"""
    return {"message": "Test updated", "test_id": test_id}
```

### Multiple Permission Checks

```python
from fastapi import APIRouter, Depends
from app.middleware import require_project_manage, require_test_manage

router = APIRouter(prefix="/api/v1/projects")

@router.post("/{project_id}/test-cases")
async def create_test_in_project(
    project_id: int,
    data: dict,
    # Both permissions required
    project_user: dict = Depends(require_project_manage),
    test_user: dict = Depends(require_test_manage),
):
    """Create test case in project - requires both permissions"""
    return {"message": "Test created in project"}
```

---

## Comparison with Node.js Middleware

| Node.js (Express)         | Python (FastAPI)                    |
| ------------------------- | ----------------------------------- |
| `authMiddleware`          | `get_current_user` (Depends)        |
| `authorize(...roles)`     | `RoleChecker(roles)` (Depends)      |
| `requirePermission(perm)` | `PermissionChecker(perm)` (Depends) |
| `sqlInjectionGuard()`     | `SQLInjectionGuardMiddleware`       |
| `xssGuard()`              | `XSSGuardMiddleware`                |
| `rateLimiter`             | `RateLimitMiddleware`               |
| `errorHandler`            | `ErrorHandlerMiddleware`            |

---

## Best Practices

### 1. Middleware Order Matters

```python
# Correct order:
# 1. CORS
# 2. Security Headers
# 3. Compression
# 4. Input Validation (SQL/XSS)
# 5. Rate Limiting
# 6. Logging
# 7. Error Handler (last)
```

### 2. Use Dependencies for Route Protection

```python
# ✅ Good - Using Depends
@router.get("/protected")
async def protected_route(user: dict = Depends(get_current_user)):
    return {"data": "protected"}

# ❌ Bad - Manual token verification
@router.get("/protected")
async def protected_route(request: Request):
    token = request.headers.get("Authorization")
    # Manual verification...
```

### 3. Combine Authentication and Authorization

```python
# ✅ Good - Clear and explicit
@router.delete("/projects/{project_id}")
async def delete_project(
    project_id: int,
    user: dict = Depends(require_project_delete)
):
    return {"message": "Project deleted"}

# ❌ Bad - Manual role checking
@router.delete("/projects/{project_id}")
async def delete_project(project_id: int, user: dict = Depends(get_current_user)):
    if user["role"] not in ["admin", "qa_lead"]:
        raise HTTPException(403, "Forbidden")
    return {"message": "Project deleted"}
```

### 4. Skip Fields in Security Middleware

```python
# Always skip sensitive fields from injection checks
app.add_middleware(
    SQLInjectionGuardMiddleware,
    skip_fields={"password", "token", "refreshToken", "secret"},
)
```

---

## Testing Middleware

### Test Authentication

```python
from fastapi.testclient import TestClient

def test_protected_route_without_auth():
    response = client.get("/api/v1/profile")
    assert response.status_code == 401

def test_protected_route_with_auth():
    headers = {"Authorization": f"Bearer {valid_token}"}
    response = client.get("/api/v1/profile", headers=headers)
    assert response.status_code == 200
```

### Test Authorization

```python
def test_admin_route_as_user():
    headers = {"Authorization": f"Bearer {user_token}"}
    response = client.get("/api/v1/admin/users", headers=headers)
    assert response.status_code == 403

def test_admin_route_as_admin():
    headers = {"Authorization": f"Bearer {admin_token}"}
    response = client.get("/api/v1/admin/users", headers=headers)
    assert response.status_code == 200
```

---

## Troubleshooting

### Issue: 401 Unauthorized on valid token

**Solution:** Check JWT_SECRET_KEY and JWT_ALGORITHM in settings

### Issue: 403 Forbidden with correct role

**Solution:** Verify role name matches exactly (case-sensitive)

### Issue: Rate limit too strict

**Solution:** Adjust `calls` and `period` in RateLimitMiddleware

### Issue: SQL injection false positives

**Solution:** Add fields to `skip_fields` or set `strict_mode=False`

---

## Related Documentation

- FastAPI Dependencies: https://fastapi.tiangolo.com/tutorial/dependencies/
- FastAPI Middleware: https://fastapi.tiangolo.com/tutorial/middleware/
- JWT Authentication: https://fastapi.tiangolo.com/tutorial/security/
