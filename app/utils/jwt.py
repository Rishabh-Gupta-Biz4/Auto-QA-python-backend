from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import JWTError, jwt
import re
from app.core.config import get_settings

settings = get_settings()

ALGORITHM = "HS256"


def convert_time_to_seconds(time_str: str) -> int:
    """Convert time string (e.g., '24h', '7d') to seconds."""
    time_map = {
        's': 1,
        'm': 60,
        'h': 3600,
        'd': 86400
    }
    
    match = re.match(r'^(\d+)([smhd])$', time_str)
    if not match:
        raise ValueError(f"Invalid time format: {time_str}")
    
    value, unit = match.groups()
    return int(value) * time_map[unit]


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire_seconds = convert_time_to_seconds(settings.JWT_EXPIRES_IN)
        expire = datetime.utcnow() + timedelta(seconds=expire_seconds)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "iss": settings.JWT_ISSUER,
        "aud": settings.JWT_AUDIENCE
    })
    
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt


def create_refresh_token(data: Dict[str, Any]) -> str:
    to_encode = data.copy()
    expire_seconds = convert_time_to_seconds(settings.JWT_REFRESH_EXPIRES_IN)
    expire = datetime.utcnow() + timedelta(seconds=expire_seconds)
    
    to_encode.update({
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh"
    })
    
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=ALGORITHM)
    return encoded_jwt


def decode_access_token(token: str) -> Optional[Dict[str, Any]]:
    """Decode and verify JWT access token."""
    try:
        payload = jwt.decode(
            token, 
            settings.JWT_SECRET, 
            algorithms=[ALGORITHM],
            audience=settings.JWT_AUDIENCE,
            issuer=settings.JWT_ISSUER
        )
        return payload
    except JWTError:
        return None
