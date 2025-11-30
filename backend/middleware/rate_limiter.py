"""
Rate limiting middleware to prevent API abuse.
Uses in-memory cache for development, Redis for production.
"""

from functools import wraps
from typing import Callable, Optional
from flask import request, g
from datetime import datetime, timedelta
import logging

from backend.core.exceptions import RateLimitExceededError
from backend.config import config

logger = logging.getLogger(__name__)


class InMemoryRateLimiter:
    """
    Simple in-memory rate limiter for development.
    In production, use Redis for distributed rate limiting.
    """
    
    def __init__(self):
        self._requests = {}  # {identifier: [(timestamp, count), ...]}
        self._cleanup_interval = timedelta(minutes=2)
        self._last_cleanup = datetime.now()
    
    def _cleanup_old_entries(self) -> None:
        """Remove entries older than 1 minute."""
        now = datetime.now()
        
        if now - self._last_cleanup < self._cleanup_interval:
            return
        
        cutoff = now - timedelta(minutes=1)
        
        for identifier in list(self._requests.keys()):
            self._requests[identifier] = [
                (ts, count) for ts, count in self._requests[identifier]
                if ts > cutoff
            ]
            
            if not self._requests[identifier]:
                del self._requests[identifier]
        
        self._last_cleanup = now
    
    def is_allowed(self, identifier: str, limit: int) -> tuple[bool, int]:
        """
        Check if request is allowed under rate limit.
        
        Args:
            identifier: Unique identifier (user ID or IP address).
            limit: Maximum requests allowed per minute.
        
        Returns:
            tuple: (is_allowed, remaining_requests)
        """
        self._cleanup_old_entries()
        
        now = datetime.now()
        cutoff = now - timedelta(minutes=1)
        
        # Get requests in the last minute
        if identifier not in self._requests:
            self._requests[identifier] = []
        
        recent_requests = [
            (ts, count) for ts, count in self._requests[identifier]
            if ts > cutoff
        ]
        
        total_requests = sum(count for _, count in recent_requests)
        
        if total_requests >= limit:
            return False, 0
        
        # Add current request
        recent_requests.append((now, 1))
        self._requests[identifier] = recent_requests
        
        remaining = limit - total_requests - 1
        return True, remaining


# Global rate limiter instance
_rate_limiter = InMemoryRateLimiter()


def get_rate_limit_identifier() -> str:
    """
    Get unique identifier for rate limiting.
    Uses user ID if authenticated, otherwise IP address.
    
    Returns:
        str: Unique identifier for rate limiting.
    """
    user_id = getattr(g, 'user_id', None)
    
    if user_id:
        return f"user:{user_id}"
    
    # Fall back to IP address for unauthenticated requests
    ip_address = request.remote_addr or 'unknown'
    return f"ip:{ip_address}"


def rate_limit(limit: Optional[int] = None) -> Callable:
    """
    Decorator to apply rate limiting to a route.
    
    Args:
        limit: Custom rate limit (requests per minute). 
               If None, uses default from config.
    
    Usage:
        @app.route('/api/search')
        @rate_limit(limit=50)
        def search():
            return {'results': [...]}
    
    Raises:
        RateLimitExceededError: If rate limit is exceeded.
    """
    def decorator(f: Callable) -> Callable:
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Determine rate limit
            user_role = getattr(g, 'user_role', None)
            
            if limit is not None:
                max_requests = limit
            elif user_role in ['admin', 'super_admin']:
                max_requests = config.ADMIN_RATE_LIMIT_PER_MINUTE
            else:
                max_requests = config.RATE_LIMIT_PER_MINUTE
            
            # Check rate limit
            identifier = get_rate_limit_identifier()
            is_allowed, remaining = _rate_limiter.is_allowed(identifier, max_requests)
            
            if not is_allowed:
                logger.warning(
                    f"Rate limit exceeded for {identifier} "
                    f"(limit: {max_requests}/min)"
                )
                raise RateLimitExceededError(
                    f"Rate limit exceeded. Maximum {max_requests} requests per minute."
                )
            
            # Add rate limit headers to response
            response = f(*args, **kwargs)
            
            # If response is a tuple (data, status_code), handle it
            if isinstance(response, tuple):
                data, status_code = response[0], response[1]
                # Add headers if response is a Flask Response object
                if hasattr(data, 'headers'):
                    data.headers['X-RateLimit-Limit'] = str(max_requests)
                    data.headers['X-RateLimit-Remaining'] = str(remaining)
                return response
            elif hasattr(response, 'headers'):
                response.headers['X-RateLimit-Limit'] = str(max_requests)
                response.headers['X-RateLimit-Remaining'] = str(remaining)
            
            return response
        
        return decorated_function
    
    return decorator


def reset_rate_limit(identifier: str) -> None:
    """
    Reset rate limit for a specific identifier.
    Useful for testing or admin overrides.
    
    Args:
        identifier: The identifier to reset.
    """
    if identifier in _rate_limiter._requests:
        del _rate_limiter._requests[identifier]
        logger.info(f"Rate limit reset for {identifier}")
