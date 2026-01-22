"""Email service for sending emails."""

import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def send_email(
    to_email: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None
) -> bool:
    """
    Send an email.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Plain text email body
        html_body: Optional HTML email body
        
    Returns:
        True if email sent successfully, False otherwise
    """
    # TODO: Implement actual email sending using SMTP or email service
    # For now, just log the email
    logger.info(f"Sending email to {to_email}")
    logger.info(f"Subject: {subject}")
    logger.info(f"Body: {body}")
    
    # Simulate successful send
    return True


async def send_otp_email(to_email: str, otp: str) -> bool:
    """
    Send OTP email to user.
    
    Args:
        to_email: Recipient email address
        otp: OTP code to send
        
    Returns:
        True if email sent successfully, False otherwise
    """
    subject = "Your OTP Code - Auto QA"
    body = f"""
    Hello,
    
    Your OTP code is: {otp}
    
    This code will expire in 10 minutes.
    
    If you didn't request this code, please ignore this email.
    
    Best regards,
    Auto QA Team
    """
    
    return await send_email(to_email, subject, body)


async def send_welcome_email(to_email: str, name: str) -> bool:
    """
    Send welcome email to new user.
    
    Args:
        to_email: Recipient email address
        name: User's name
        
    Returns:
        True if email sent successfully, False otherwise
    """
    subject = "Welcome to Auto QA!"
    body = f"""
    Hello {name},
    
    Welcome to Auto QA Testing Platform!
    
    We're excited to have you on board.
    
    Best regards,
    Auto QA Team
    """
    
    return await send_email(to_email, subject, body)
