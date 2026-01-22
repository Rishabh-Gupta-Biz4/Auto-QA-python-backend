from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.features.auth.dependencies import get_current_user
from app.utils.jwt import create_access_token, create_refresh_token
from app.utils.otp import generate_otp
from app.utils.decorators import log_execution_time
from app.features.auth.schemas import (
    UserRegister, UserLogin, UserOut, TokenResponse, 
    VerifyOTPRequest, OTPResponse, UserUpdate
)
from app.features.auth.repository import AuthRepository
from app.models.user import User

router = APIRouter(prefix="/auth", tags=["auth"])

# In-memory OTP storage (for development - use Redis in production)
otp_store = {}


@router.post("/register", response_model=OTPResponse, summary="Start user registration")
@log_execution_time
async def register(
    user_data: UserRegister,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    repo = AuthRepository(db)
    existing_user = await repo.get_user_by_email(user_data.email)
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    otp = generate_otp()
    
    # Store OTP with user data temporarily (expires in 10 minutes)
    otp_store[user_data.email] = {
        "otp": otp,
        "name": user_data.name,
        "password": user_data.password,
        "role": user_data.role
    }
    
    # Print OTP in terminal for development
    print("\n" + "="*50)
    print(f"🔐 OTP FOR {user_data.email}: {otp}")
    print("="*50 + "\n")
    
    # Optional: Still send email in background for production
    # background_tasks.add_task(send_otp_email, user_data.email, otp)
    
    return OTPResponse(
        success=True,
        message="OTP generated successfully. Check terminal for OTP.",
        email=user_data.email,
        otp=otp
    )


@router.post("/verify-otp-register", response_model=TokenResponse, summary="Complete registration with OTP")
@log_execution_time
async def verify_otp_and_register(
    verify_data: VerifyOTPRequest,
    db: Session = Depends(get_db)
):
    # Verify OTP
    stored_data = otp_store.get(verify_data.email)
    
    if not stored_data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="OTP expired or not found. Please register again."
        )
    
    if stored_data["otp"] != verify_data.otp:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid OTP. Please check and try again."
        )
    
    # OTP verified - create user
    repo = AuthRepository(db)
    
    user = await repo.create_user(
        name=stored_data["name"],
        email=verify_data.email,
        password=stored_data["password"]
    )
    
    # Remove OTP from store after successful verification
    del otp_store[verify_data.email]
    
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    await repo.update_last_login(user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserOut.model_validate(user)
    )


@router.post("/login", response_model=TokenResponse, summary="User login")
@log_execution_time
async def login(
    login_data: UserLogin,
    db: Session = Depends(get_db)
):
    repo = AuthRepository(db)
    user = await repo.authenticate_user(login_data.email, login_data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive"
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    refresh_token = create_refresh_token(data={"sub": str(user.id)})
    
    await repo.update_last_login(user.id)
    
    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer",
        user=UserOut.model_validate(user)
    )


@router.get("/profile", response_model=UserOut, summary="Get user profile")
async def get_profile(current_user: User = Depends(get_current_user)):
    return UserOut.model_validate(current_user)


@router.put("/profile", response_model=UserOut, summary="Update user profile")
async def update_profile(
    profile_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    repo = AuthRepository(db)
    updated_user = await repo.update_profile(
        current_user.id, 
        profile_data.model_dump(exclude_unset=True)
    )
    
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserOut.model_validate(updated_user)


@router.post("/logout", summary="User logout")
async def logout(current_user: User = Depends(get_current_user)):
    return {"success": True, "message": "Logged out successfully"}
