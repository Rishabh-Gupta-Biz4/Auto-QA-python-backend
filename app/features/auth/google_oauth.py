from fastapi import APIRouter, HTTPException, Request, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config
from typing import Optional
import logging
from app.core.database import get_db
from app.core.config import get_settings
from app.utils.jwt import create_access_token, create_refresh_token
from app.features.auth.repository import AuthRepository
from app.models.user import User
from urllib.parse import urlencode
import json

logger = logging.getLogger(__name__)
settings = get_settings()

router = APIRouter(prefix="/auth", tags=["google-oauth"])

config = Config(environ={
    "GOOGLE_CLIENT_ID": settings.GOOGLE_CLIENT_ID or "",
    "GOOGLE_CLIENT_SECRET": settings.GOOGLE_CLIENT_SECRET or "",
})

oauth = OAuth(config)

if settings.is_google_oauth_configured:
    oauth.register(
        name='google',
        client_id=settings.GOOGLE_CLIENT_ID,
        client_secret=settings.GOOGLE_CLIENT_SECRET,
        server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
        client_kwargs={
            'scope': 'openid email profile'
        }
    )


@router.get("/google", summary="Initiate Google OAuth")
async def google_login(request: Request):
    if not settings.is_google_oauth_configured:
        raise HTTPException(
            status_code=503,
            detail="Google OAuth is not configured"
        )
    
    redirect_uri = settings.GOOGLE_CALLBACK_URL
    return await oauth.google.authorize_redirect(request, redirect_uri)


@router.get("/google/callback", summary="Google OAuth callback")
async def google_callback(
    request: Request,
    db: Session = Depends(get_db)
):
    if not settings.is_google_oauth_configured:
        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/login?error=oauth_not_configured"
        )
    
    try:
        token = await oauth.google.authorize_access_token(request)
        user_info = token.get('userinfo')
        
        if not user_info:
            logger.error("No user info returned from Google")
            return RedirectResponse(
                url=f"{settings.FRONTEND_URL}/login?error=no_user_info"
            )
        
        email = user_info.get('email')
        name = user_info.get('name')
        google_id = user_info.get('sub')
        picture = user_info.get('picture')
        
        if not email or not google_id:
            logger.error("Missing required user info from Google")
            return RedirectResponse(
                url=f"{settings.FRONTEND_URL}/login?error=missing_info"
            )
        
        repo = AuthRepository(db)
        user = await repo.get_user_by_email(email)
        
        if user:
            if user.google_id and user.google_id != google_id:
                logger.error(f"Google ID mismatch for user {email}")
                return RedirectResponse(
                    url=f"{settings.FRONTEND_URL}/login?error=account_mismatch"
                )
            
            if not user.google_id:
                user.google_id = google_id
                user.profile_picture = picture
                user.email_verified = True
                db.commit()
        else:
            user_data = {
                'name': name,
                'email': email,
                'password': '',
                'google_id': google_id,
                'profile_picture': picture,
                'email_verified': True,
                'role': 'qa_engineer',
                'is_active': True
            }
            
            user = User(**user_data)
            db.add(user)
            db.commit()
            db.refresh(user)
            
            logger.info(f"Created new user via Google OAuth: {email}")
        
        await repo.update_last_login(user.id)
        
        access_token = create_access_token(data={"sub": str(user.id)})
        refresh_token = create_refresh_token(data={"sub": str(user.id)})
        
        user_data_json = json.dumps({
            "id": user.id,
            "name": user.name,
            "email": user.email,
            "role": user.role.value,
            "profilePicture": user.profile_picture
        })
        
        redirect_url = (
            f"{settings.FRONTEND_URL}/auth/google/callback?"
            f"token={access_token}&"
            f"refreshToken={refresh_token}&"
            f"user={user_data_json}"
        )
        
        logger.info(f"Google OAuth successful for user: {email}")
        return RedirectResponse(url=redirect_url)
        
    except Exception as e:
        logger.error(f"Google OAuth callback error: {str(e)}", exc_info=True)
        return RedirectResponse(
            url=f"{settings.FRONTEND_URL}/login?error=server_error"
        )


@router.get("/google/status", summary="Check Google OAuth status")
async def google_auth_status():
    return {
        "success": True,
        "data": {
            "googleAuthEnabled": settings.is_google_oauth_configured,
            "callbackURL": settings.GOOGLE_CALLBACK_URL if settings.is_google_oauth_configured else "Not configured"
        }
    }
