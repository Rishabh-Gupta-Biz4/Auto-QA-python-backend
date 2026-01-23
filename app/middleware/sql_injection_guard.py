"""
SQL Injection and XSS Detection Middleware for FastAPI.
Equivalent to Node.js sql-injection-guard.ts middleware.
"""

import logging
import re
from typing import Any, Dict, List, Optional, Set

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)


class InputSanitizer:
    """Utility class for detecting malicious input patterns."""

    # SQL injection patterns
    SQL_PATTERNS = [
        r"(\b(SELECT|INSERT|UPDATE|DELETE|DROP|CREATE|ALTER|EXEC|EXECUTE)\b)",
        r"(--|\#|\/\*|\*\/)",
        r"(\bOR\b.*=.*)",
        r"(\bAND\b.*=.*)",
        r"(;.*\b(DROP|DELETE|UPDATE|INSERT)\b)",
        r"(\bUNION\b.*\bSELECT\b)",
        r"(\'\s*OR\s*\'1\'\s*=\s*\'1)",
        r"(\'\s*OR\s*1\s*=\s*1)",
        r"(\\x[0-9a-fA-F]{2})",  # Hex encoding
        r"(\%27|\%23|\%2D\%2D)",  # URL encoded SQL chars
    ]

    # XSS patterns
    XSS_PATTERNS = [
        r"(<script[^>]*>.*?</script>)",
        r"(<iframe[^>]*>.*?</iframe>)",
        r"(javascript:)",
        r"(on\w+\s*=)",  # Event handlers like onclick=
        r"(<img[^>]*src[^>]*>)",
        r"(<object[^>]*>.*?</object>)",
        r"(<embed[^>]*>)",
        r"(<applet[^>]*>.*?</applet>)",
        r"(eval\s*\()",
        r"(expression\s*\()",
    ]

    @classmethod
    def detect_sql_injection(cls, value: str) -> bool:
        """
        Detect potential SQL injection in input.

        Args:
            value: Input string to check

        Returns:
            True if SQL injection pattern detected
        """
        for pattern in cls.SQL_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        return False

    @classmethod
    def detect_xss(cls, value: str) -> bool:
        """
        Detect potential XSS in input.

        Args:
            value: Input string to check

        Returns:
            True if XSS pattern detected
        """
        for pattern in cls.XSS_PATTERNS:
            if re.search(pattern, value, re.IGNORECASE):
                return True
        return False


class SQLInjectionGuardMiddleware(BaseHTTPMiddleware):
    """
    Middleware to detect and block SQL injection attempts.

    Usage:
        app.add_middleware(
            SQLInjectionGuardMiddleware,
            strict_mode=True,
            check_query=True,
            check_body=True,
            skip_fields=["password", "token"]
        )
    """

    def __init__(
        self,
        app,
        strict_mode: bool = True,
        check_query: bool = True,
        check_body: bool = True,
        check_headers: bool = False,
        skip_fields: Optional[Set[str]] = None,
        error_message: str = "Invalid input detected",
        log_attempts: bool = True,
    ):
        """
        Initialize SQL injection guard middleware.

        Args:
            app: FastAPI application
            strict_mode: Block requests with suspicious input
            check_query: Check query parameters
            check_body: Check request body
            check_headers: Check request headers
            skip_fields: Fields to skip checking (e.g., password)
            error_message: Custom error message
            log_attempts: Log detection attempts
        """
        super().__init__(app)
        self.strict_mode = strict_mode
        self.check_query = check_query
        self.check_body = check_body
        self.check_headers = check_headers
        self.skip_fields = skip_fields or {"password", "token", "refreshToken", "access_token"}
        self.error_message = error_message
        self.log_attempts = log_attempts

    def _check_value(
        self, value: Any, location: str, field: str, suspicious_inputs: List[Dict[str, str]]
    ) -> None:
        """Check a single value for SQL injection."""
        if isinstance(value, str) and field not in self.skip_fields:
            if InputSanitizer.detect_sql_injection(value):
                suspicious_inputs.append(
                    {"location": location, "field": field, "value": value[:100] + "..."}
                )

    def _check_dict(
        self,
        obj: Dict[str, Any],
        location: str,
        suspicious_inputs: List[Dict[str, str]],
        prefix: str = "",
    ) -> None:
        """Recursively check dictionary for SQL injection."""
        for key, value in obj.items():
            full_key = f"{prefix}.{key}" if prefix else key

            if isinstance(value, str):
                self._check_value(value, location, full_key, suspicious_inputs)
            elif isinstance(value, dict):
                self._check_dict(value, location, suspicious_inputs, full_key)
            elif isinstance(value, list):
                for idx, item in enumerate(value):
                    if isinstance(item, str):
                        self._check_value(item, location, f"{full_key}[{idx}]", suspicious_inputs)
                    elif isinstance(item, dict):
                        self._check_dict(item, location, suspicious_inputs, f"{full_key}[{idx}]")

    async def dispatch(self, request: Request, call_next):
        """
        Check request for SQL injection attempts.

        Args:
            request: Incoming HTTP request
            call_next: Next middleware or route handler

        Returns:
            HTTP response or error if suspicious input detected
        """
        suspicious_inputs: List[Dict[str, str]] = []

        try:
            # Check query parameters
            if self.check_query and request.query_params:
                self._check_dict(dict(request.query_params), "query", suspicious_inputs)

            # Check request body
            if self.check_body and request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.json()
                    if isinstance(body, dict):
                        self._check_dict(body, "body", suspicious_inputs)
                except Exception:
                    pass  # Body might not be JSON

            # Check headers (optional)
            if self.check_headers:
                headers_to_check = ["referer", "user-agent", "x-forwarded-for"]
                for header in headers_to_check:
                    value = request.headers.get(header)
                    if value:
                        self._check_value(value, "headers", header, suspicious_inputs)

            # If suspicious input detected
            if suspicious_inputs:
                if self.log_attempts:
                    logger.warning(
                        "SQL Injection attempt detected",
                        extra={
                            "ip": request.client.host if request.client else "unknown",
                            "method": request.method,
                            "path": request.url.path,
                            "suspicious_inputs": suspicious_inputs,
                            "user_agent": request.headers.get("user-agent"),
                        },
                    )

                if self.strict_mode:
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content={
                            "success": False,
                            "message": self.error_message,
                            "code": "INVALID_INPUT",
                        },
                    )

            # Process request normally
            response = await call_next(request)
            return response

        except Exception as e:
            logger.error(f"Error in SQL injection guard middleware: {str(e)}")
            return await call_next(request)


class XSSGuardMiddleware(BaseHTTPMiddleware):
    """
    Middleware to detect and block XSS attempts.

    Usage:
        app.add_middleware(
            XSSGuardMiddleware,
            strict_mode=True,
            check_query=True,
            check_body=True
        )
    """

    def __init__(
        self,
        app,
        strict_mode: bool = True,
        check_query: bool = True,
        check_body: bool = True,
        skip_fields: Optional[Set[str]] = None,
        error_message: str = "Invalid input detected",
        log_attempts: bool = True,
    ):
        """Initialize XSS guard middleware."""
        super().__init__(app)
        self.strict_mode = strict_mode
        self.check_query = check_query
        self.check_body = check_body
        self.skip_fields = skip_fields or {"password", "token", "refreshToken"}
        self.error_message = error_message
        self.log_attempts = log_attempts

    def _check_value(
        self, value: Any, location: str, field: str, suspicious_inputs: List[Dict[str, str]]
    ) -> None:
        """Check a single value for XSS."""
        if isinstance(value, str) and field not in self.skip_fields:
            if InputSanitizer.detect_xss(value):
                suspicious_inputs.append(
                    {"location": location, "field": field, "value": value[:100] + "..."}
                )

    def _check_dict(
        self,
        obj: Dict[str, Any],
        location: str,
        suspicious_inputs: List[Dict[str, str]],
        prefix: str = "",
    ) -> None:
        """Recursively check dictionary for XSS."""
        for key, value in obj.items():
            full_key = f"{prefix}.{key}" if prefix else key

            if isinstance(value, str):
                self._check_value(value, location, full_key, suspicious_inputs)
            elif isinstance(value, dict):
                self._check_dict(value, location, suspicious_inputs, full_key)
            elif isinstance(value, list):
                for idx, item in enumerate(value):
                    if isinstance(item, str):
                        self._check_value(item, location, f"{full_key}[{idx}]", suspicious_inputs)
                    elif isinstance(item, dict):
                        self._check_dict(item, location, suspicious_inputs, f"{full_key}[{idx}]")

    async def dispatch(self, request: Request, call_next):
        """Check request for XSS attempts."""
        suspicious_inputs: List[Dict[str, str]] = []

        try:
            if self.check_query and request.query_params:
                self._check_dict(dict(request.query_params), "query", suspicious_inputs)

            if self.check_body and request.method in ["POST", "PUT", "PATCH"]:
                try:
                    body = await request.json()
                    if isinstance(body, dict):
                        self._check_dict(body, "body", suspicious_inputs)
                except Exception:
                    pass

            if suspicious_inputs:
                if self.log_attempts:
                    logger.warning(
                        "XSS attempt detected",
                        extra={
                            "ip": request.client.host if request.client else "unknown",
                            "method": request.method,
                            "path": request.url.path,
                            "suspicious_inputs": suspicious_inputs,
                        },
                    )

                if self.strict_mode:
                    return JSONResponse(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        content={
                            "success": False,
                            "message": self.error_message,
                            "code": "INVALID_INPUT",
                        },
                    )

            response = await call_next(request)
            return response

        except Exception as e:
            logger.error(f"Error in XSS guard middleware: {str(e)}")
            return await call_next(request)
