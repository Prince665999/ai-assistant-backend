"""
Request ID middleware for tracing requests through the system.
"""

import uuid
from typing import Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware


class RequestIDMiddleware(BaseHTTPMiddleware):
    """
    Middleware to add a unique request ID to each request.
    This allows tracing a request through all logs.
    """
    
    async def dispatch(self, request: Request, call_next: Callable):
        # Get request ID from header or generate new one
        request_id = request.headers.get("X-Request-ID")
        if not request_id:
            request_id = str(uuid.uuid4())
        
        # Store request ID in request state
        request.state.request_id = request_id
        
        # Also store in scope for other middleware
        request.scope["request_id"] = request_id
        
        # Add to response headers
        response = await call_next(request)
        
        # Add request ID to response headers
        response.headers["X-Request-ID"] = request_id
        
        return response


def get_request_id(request: Request) -> str:
    """Get request ID from request."""
    return getattr(request.state, "request_id", "unknown")


def log_with_request_id(request: Request, message: str, level: str = "info"):
    """
    Log a message with request ID context.
    """
    request_id = get_request_id(request)
    from app.core.logging import logger
    
    getattr(logger, level)(
        message,
        extra={"request_id": request_id}
    )