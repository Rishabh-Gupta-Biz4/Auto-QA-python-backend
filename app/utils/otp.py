"""OTP generation and validation utilities."""

import random
import string
from typing import Optional


def generate_otp(length: int = 6) -> str:
    """
    Generate a random OTP code.
    
    Args:
        length: Length of OTP code (default 6)
        
    Returns:
        OTP string of specified length
    """
    return ''.join(random.choices(string.digits, k=length))


def verify_otp(stored_otp: str, provided_otp: str) -> bool:
    """
    Verify if provided OTP matches stored OTP.
    
    Args:
        stored_otp: The OTP stored in system
        provided_otp: The OTP provided by user
        
    Returns:
        True if OTPs match, False otherwise
    """
    return stored_otp == provided_otp


async def send_otp_email(email: str, otp: str) -> bool:
    """
    Send OTP via email (placeholder - implement with actual email service).
    
    Args:
        email: Recipient email address
        otp: OTP code to send
        
    Returns:
        True if email sent successfully, False otherwise
    """
    # For development, just print to terminal
    print(f"\n{'='*50}")
    print(f"🔐 OTP FOR {email}: {otp}")
    print(f"{'='*50}\n")
    return True
