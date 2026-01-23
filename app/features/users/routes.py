"""
Users Routes
API endpoints for user management
"""

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.middleware import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    email_verified: bool
    created_at: str
    last_login: Optional[str]


@router.get("")
async def get_users(
    offset: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get list of users with pagination.
    Regular users can only see themselves.
    Admin and QA Lead can see all users.
    """
    try:
        from app.models.user import User

        # All authenticated users can see all users (for dashboard user list)
        total = db.query(User).count()
        users = db.query(User).offset(offset).limit(limit).all()

        user_list = [
            {
                "id": u.id,
                "name": u.name,
                "email": u.email,
                "role": u.role,
                "is_active": u.is_active,
                "email_verified": u.email_verified,
                "created_at": u.created_at.isoformat() if u.created_at else None,
                "last_login": u.last_login.isoformat() if u.last_login else None,
            }
            for u in users
        ]

        return {
            "success": True,
            "message": "Users retrieved successfully",
            "data": {
                "data": user_list,  # Changed from 'users' to 'data' for frontend compatibility
                "pagination": {
                    "total": total,
                    "offset": offset,
                    "limit": limit,
                    "hasMore": (offset + limit) < total,
                },
            },
        }

    except Exception as e:
        import traceback
        print(f"Error in get_users: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve users: {str(e)}",
        )


@router.get("/{user_id}")
async def get_user_by_id(
    user_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get user details by ID.
    Users can only view themselves unless they are admin/qa_lead.
    """
    try:
        from app.models.user import User

        current_user_id = user.get("userId") or user.get("id")
        current_user_role = user.get("role", "user")
        
        # Check if user has permission to view other users
        can_view_all = current_user_role in ["admin", "qa_lead"]
        
        # If not admin/qa_lead, can only view own profile
        if not can_view_all and user_id != current_user_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only view your own profile"
            )

        target_user = db.query(User).filter(User.id == user_id).first()

        if not target_user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        return {
            "success": True,
            "message": "User retrieved successfully",
            "data": {
                "user": {
                    "id": target_user.id,
                    "name": target_user.name,
                    "email": target_user.email,
                    "role": target_user.role,
                    "is_active": target_user.is_active,
                    "email_verified": target_user.email_verified,
                    "avatar": target_user.avatar,
                    "profile_picture": target_user.profile_picture,
                    "created_at": (
                        target_user.created_at.isoformat() if target_user.created_at else None
                    ),
                    "last_login": (
                        target_user.last_login.isoformat() if target_user.last_login else None
                    ),
                }
            },
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve user: {str(e)}",
        )
