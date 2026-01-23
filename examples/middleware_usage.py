"""
Example usage of middleware in FastAPI routes.
Demonstrates authentication, authorization, and permission checking.
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel

from app.middleware import (
    Permission,
    create_permission_checker,
    create_role_checker,
    get_current_user,
    get_optional_user,
    require_admin,
    require_bug_create,
    require_project_create,
    require_qa_lead,
    require_test_generation,
    require_test_manage,
)

# Example router
router = APIRouter(prefix="/api/v1/examples", tags=["Examples"])


# ============================================================================
# EXAMPLE 1: Basic Authentication
# ============================================================================


@router.get("/profile")
async def get_profile(user: dict = Depends(get_current_user)):
    """
    Get user profile - requires authentication.

    Headers:
        Authorization: Bearer <token>

    Returns:
        User profile information
    """
    return {
        "user_id": user["userId"],
        "email": user["email"],
        "role": user["role"],
        "message": "Profile retrieved successfully",
    }


# ============================================================================
# EXAMPLE 2: Optional Authentication
# ============================================================================


@router.get("/public-or-private")
async def public_or_private_route(user: Optional[dict] = Depends(get_optional_user)):
    """
    Route accessible with or without authentication.
    Returns different data based on authentication status.
    """
    if user:
        return {
            "message": f"Welcome back, {user['email']}!",
            "authenticated": True,
            "user_id": user["userId"],
        }
    return {"message": "Welcome, guest!", "authenticated": False}


# ============================================================================
# EXAMPLE 3: Role-Based Authorization
# ============================================================================


@router.get("/admin-only")
async def admin_only_route(user: dict = Depends(require_admin)):
    """
    Admin-only route.
    Only users with 'admin' role can access.
    """
    return {"message": "Admin access granted", "admin_id": user["userId"]}


@router.get("/qa-lead-only")
async def qa_lead_route(user: dict = Depends(require_qa_lead)):
    """
    QA Lead route.
    Accessible by 'admin' and 'qa_lead' roles.
    """
    return {"message": "QA Lead access granted", "user_role": user["role"]}


# ============================================================================
# EXAMPLE 4: Custom Role Checker
# ============================================================================

# Create custom role checker for premium users
require_premium = create_role_checker("admin", "premium", "qa_lead")


@router.get("/premium-feature")
async def premium_feature(user: dict = Depends(require_premium)):
    """
    Premium feature route.
    Accessible by admin, premium, and qa_lead roles.
    """
    return {
        "message": "Premium feature access granted",
        "user_role": user["role"],
        "feature": "Advanced Analytics",
    }


# ============================================================================
# EXAMPLE 5: Permission-Based Authorization
# ============================================================================


class TestCaseCreate(BaseModel):
    title: str
    description: str
    priority: str


@router.post("/test-cases/generate")
async def generate_test_cases(user: dict = Depends(require_test_generation)):
    """
    Generate test cases - requires GENERATE_TEST_CASES permission.
    Accessible by: user, qa_engineer, developer, qa_lead, premium, admin
    """
    return {
        "message": "Test cases generated successfully",
        "generated_by": user["userId"],
        "count": 10,
    }


@router.put("/test-cases/{test_id}")
async def update_test_case(
    test_id: int, data: TestCaseCreate, user: dict = Depends(require_test_manage)
):
    """
    Update test case - requires MANAGE_TEST_CASES permission.
    Accessible by: qa_engineer, developer, qa_lead, premium, admin
    """
    return {
        "message": "Test case updated successfully",
        "test_id": test_id,
        "updated_by": user["userId"],
    }


# ============================================================================
# EXAMPLE 6: Multiple Permission Checks
# ============================================================================


@router.post("/projects/{project_id}/test-cases")
async def create_test_in_project(
    project_id: int,
    data: TestCaseCreate,
    # User must have both permissions
    project_user: dict = Depends(require_project_create),
    test_user: dict = Depends(require_test_manage),
):
    """
    Create test case in project.
    Requires both CREATE_PROJECTS and MANAGE_TEST_CASES permissions.
    """
    # Both dependencies ensure user has both permissions
    return {
        "message": "Test case created in project",
        "project_id": project_id,
        "test_case": data.dict(),
        "created_by": project_user["userId"],
    }


# ============================================================================
# EXAMPLE 7: Custom Permission Checker
# ============================================================================

# Create custom permission checker
require_export = create_permission_checker(Permission.EXPORT_REPORTS)


@router.get("/reports/{report_id}/export")
async def export_report(report_id: int, user: dict = Depends(require_export)):
    """
    Export report - requires EXPORT_REPORTS permission.
    """
    return {
        "message": "Report exported successfully",
        "report_id": report_id,
        "exported_by": user["userId"],
        "format": "PDF",
    }


# ============================================================================
# EXAMPLE 8: Conditional Authorization
# ============================================================================


@router.get("/bugs/{bug_id}")
async def get_bug(bug_id: int, user: dict = Depends(get_current_user)):
    """
    Get bug details.
    Any authenticated user can view bugs they created or are assigned to.
    QA leads and admins can view all bugs.
    """
    # Fetch bug from database (example)
    bug = {"id": bug_id, "created_by": 123, "assigned_to": 456}

    # Check if user has permission
    user_id = user["userId"]
    user_role = user["role"]

    if user_role in ["admin", "qa_lead"]:
        # Admins and QA leads can view all bugs
        return {"bug": bug, "access": "admin"}
    elif bug["created_by"] == user_id or bug["assigned_to"] == user_id:
        # Users can view their own bugs
        return {"bug": bug, "access": "owner"}
    else:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="You don't have access to this bug"
        )


# ============================================================================
# EXAMPLE 9: Resource Ownership Check
# ============================================================================


@router.delete("/test-cases/{test_id}")
async def delete_test_case(test_id: int, user: dict = Depends(get_current_user)):
    """
    Delete test case.
    Only the creator or admin can delete.
    """
    # Fetch test case from database (example)
    test_case = {"id": test_id, "created_by": 123}

    user_id = user["userId"]
    user_role = user["role"]

    # Check ownership or admin role
    if test_case["created_by"] != user_id and user_role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own test cases",
        )

    return {"message": "Test case deleted successfully", "test_id": test_id}


# ============================================================================
# EXAMPLE 10: Combining Multiple Checks
# ============================================================================


class BugAssignment(BaseModel):
    assigned_to: int
    priority: str


@router.put("/bugs/{bug_id}/assign")
async def assign_bug(
    bug_id: int, assignment: BugAssignment, user: dict = Depends(require_bug_create)
):
    """
    Assign bug to user.
    Requires CREATE_BUG_REPORTS permission and additional business logic.
    """
    # Additional check: Can only assign to QA engineers or developers
    # (This would be a database query in real implementation)
    assignee_role = "qa_engineer"  # Example

    if assignee_role not in ["qa_engineer", "developer", "qa_lead"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Can only assign bugs to QA engineers or developers",
        )

    return {
        "message": "Bug assigned successfully",
        "bug_id": bug_id,
        "assigned_to": assignment.assigned_to,
        "assigned_by": user["userId"],
    }


# ============================================================================
# EXAMPLE 11: Batch Operations with Permission Check
# ============================================================================


class BulkDeleteRequest(BaseModel):
    test_ids: List[int]


@router.post("/test-cases/bulk-delete")
async def bulk_delete_tests(
    request: BulkDeleteRequest, user: dict = Depends(require_test_manage)
):
    """
    Bulk delete test cases.
    Requires MANAGE_TEST_CASES permission.
    """
    deleted_count = len(request.test_ids)

    return {
        "message": f"Successfully deleted {deleted_count} test cases",
        "deleted_ids": request.test_ids,
        "deleted_by": user["userId"],
    }


# ============================================================================
# EXAMPLE 12: Rate-Limited Endpoint
# ============================================================================


@router.post("/ai/generate")
async def ai_generate(prompt: str, user: dict = Depends(get_current_user)):
    """
    AI generation endpoint.
    Rate limited by RateLimitMiddleware (100 requests per minute).
    """
    # This endpoint is automatically rate-limited by the middleware
    return {
        "message": "AI generation started",
        "prompt": prompt,
        "user_id": user["userId"],
        "note": "This endpoint is rate-limited to prevent abuse",
    }
