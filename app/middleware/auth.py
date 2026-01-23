"""
Authentication and Authorization Middleware for FastAPI.
Equivalent to Node.js auth.ts middleware.
"""

import logging
from typing import List, Optional

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.core.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

# HTTP Bearer token scheme
security = HTTPBearer()


class AuthRequest:
    """Extended request with user information."""

    def __init__(self, request: Request, user: dict):
        self.request = request
        self.user = user


def verify_token(token: str) -> dict:
    """
    Verify and decode JWT token.

    Args:
        token: JWT token string

    Returns:
        Decoded token payload

    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET_KEY,
            algorithms=[settings.JWT_ALGORITHM],
            options={"verify_aud": False}  # Disable audience verification to match Node.js
        )
        return payload
    except JWTError as e:
        logger.error(f"JWT verification failed: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> dict:
    """
    Authentication dependency for FastAPI routes.
    Extracts and verifies JWT token from Authorization header.

    Usage:
        @router.get("/protected")
        async def protected_route(user: dict = Depends(get_current_user)):
            return {"user_id": user["userId"]}

    Args:
        credentials: HTTP Bearer credentials from request header

    Returns:
        User data from JWT token

    Raises:
        HTTPException: If authentication fails
    """
    if not credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="No token provided",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    user_data = verify_token(token)

    if not user_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user_data


async def get_optional_user(
    request: Request,
) -> Optional[dict]:
    """
    Optional authentication dependency.
    Returns user if authenticated, None otherwise.

    Usage:
        @router.get("/optional-auth")
        async def route(user: Optional[dict] = Depends(get_optional_user)):
            if user:
                return {"message": f"Hello {user['email']}"}
            return {"message": "Hello guest"}

    Args:
        request: FastAPI request object

    Returns:
        User data if authenticated, None otherwise
    """
    auth_header = request.headers.get("Authorization")

    if not auth_header or not auth_header.startswith("Bearer "):
        return None

    token = auth_header[7:]  # Remove "Bearer " prefix

    try:
        user_data = verify_token(token)
        return user_data
    except HTTPException:
        return None


class RoleChecker:
    """
    Authorization dependency factory.
    Checks if authenticated user has required role(s).

    Usage:
        require_admin = RoleChecker(["admin"])
        require_qa = RoleChecker(["qa_lead", "qa_engineer"])

        @router.post("/admin-only")
        async def admin_route(user: dict = Depends(require_admin)):
            return {"message": "Admin access granted"}
    """

    def __init__(self, allowed_roles: List[str]):
        """
        Initialize role checker.

        Args:
            allowed_roles: List of roles that can access the route
        """
        self.allowed_roles = allowed_roles

    async def __call__(self, user: dict = Depends(get_current_user)) -> dict:
        """
        Check if user has required role.

        Args:
            user: User data from authentication

        Returns:
            User data if authorized

        Raises:
            HTTPException: If user doesn't have required role
        """
        user_role = user.get("role", "user")

        if user_role not in self.allowed_roles:
            logger.warning(
                f"Authorization failed: User {user.get('userId')} "
                f"with role '{user_role}' attempted to access route "
                f"requiring roles {self.allowed_roles}"
            )
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {', '.join(self.allowed_roles)}",
            )

        logger.info(
            f"Authorization granted: User {user.get('userId')} "
            f"with role '{user_role}' accessing route"
        )

        return user


# Convenient role checker instances
require_admin = RoleChecker(["admin"])
require_qa_lead = RoleChecker(["admin", "qa_lead"])
require_qa = RoleChecker(["admin", "qa_lead", "qa_engineer"])
require_developer = RoleChecker(["admin", "developer"])
require_authenticated = get_current_user


def create_role_checker(*allowed_roles: str) -> RoleChecker:
    """
    Factory function to create custom role checkers.

    Usage:
        require_premium = create_role_checker("admin", "premium", "qa_lead")

        @router.get("/premium-feature")
        async def premium_route(user: dict = Depends(require_premium)):
            return {"message": "Premium access granted"}

    Args:
        *allowed_roles: Variable number of allowed role names

    Returns:
        RoleChecker instance
    """
    return RoleChecker(list(allowed_roles))
