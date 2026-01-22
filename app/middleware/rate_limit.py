"""Rate limiting middleware."""

import logging
import time
from collections import defaultdict
from typing import Dict, Tuple
from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware to implement rate limiting.
    
    Simple in-memory rate limiting. For production, use Redis.
    """
    
    def __init__(self, app, calls: int = 100, period: int = 60):
        """
        Initialize rate limiter.
        
        Args:
            app: FastAPI application
            calls: Maximum number of calls allowed
            period: Time period in seconds
        """
        super().__init__(app)
        self.calls = calls
        self.period = period
        # Store: {ip: [(timestamp1, count1), (timestamp2, count2), ...]}
        self.clients: Dict[str, list[Tuple[float, int]]] = defaultdict(list)
    
    async def dispatch(self, request: Request, call_next):
        """
        Check rate limit before processing request.
        
        Args:
            request: Incoming HTTP request
            call_next: Next middleware or route handler
            
        Returns:
            HTTP response or rate limit error
        """
        # Get client IP
        client_ip = request.client.host if request.client else "unknown"
        
        # Skip rate limiting for health check endpoints
        if request.url.path in ["/health", "/", "/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
        
        # Current timestamp
        now = time.time()
        
        # Clean old entries
        self.clients[client_ip] = [
            (ts, count) for ts, count in self.clients[client_ip]
            if now - ts < self.period
        ]
        
        # Calculate current request count
        current_count = sum(count for _, count in self.clients[client_ip])
        
        # Check rate limit
        if current_count >= self.calls:
            logger.warning(
                f"Rate limit exceeded for {client_ip}: "
                f"{current_count} calls in {self.period}s"
            )
            return JSONResponse(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                content={
                    "detail": "Rate limit exceeded. Please try again later.",
                    "error": "rate_limit_exceeded"
                }
            )
        
        # Add current request
        self.clients[client_ip].append((now, 1))
        
        # Process request
        response = await call_next(request)
        
        # Add rate limit headers
        response.headers["X-RateLimit-Limit"] = str(self.calls)
        response.headers["X-RateLimit-Remaining"] = str(
            self.calls - current_count - 1
        )
        response.headers["X-RateLimit-Reset"] = str(
            int(now + self.period)
        )
        
        return response
