"""
Utility functions for Receptionist Agent
Shared utilities for error handling, retries, and common operations.
"""

import asyncio
import time
from datetime import datetime
from typing import Callable, Any, Optional
try:
    from openai import RateLimitError, APIError
except ImportError:
    # Fallback if OpenAI SDK not available
    RateLimitError = Exception
    APIError = Exception


async def retry_with_rate_limit_handling(
    func: Callable,
    *args,
    max_retries: int = 5,
    **kwargs
) -> Any:
    """
    Retry function with exponential backoff for rate limit errors.
    
    Args:
        func: Function to retry
        *args: Positional arguments
        max_retries: Maximum number of retries
        **kwargs: Keyword arguments
    
    Returns:
        Function result
    
    Raises:
        Exception: If all retries fail
    """
    for attempt in range(max_retries):
        try:
            return await func(*args, **kwargs) if asyncio.iscoroutinefunction(func) else func(*args, **kwargs)
        except (RateLimitError, APIError) as e:
            if attempt == max_retries - 1:
                raise
            
            # Try to extract wait time from error message
            wait_time = 2 ** attempt  # Exponential backoff
            
            error_msg = str(e).lower()
            if "retry after" in error_msg or "rate limit" in error_msg:
                # Try to parse wait time
                import re
                wait_match = re.search(r'(\d+)', error_msg)
                if wait_match:
                    wait_time = int(wait_match.group(1)) + 1
            
            print(f"Rate limit hit, waiting {wait_time} seconds before retry {attempt + 1}/{max_retries}...")
            await asyncio.sleep(wait_time) if asyncio.iscoroutinefunction(func) else time.sleep(wait_time)
        except Exception as e:
            # For non-rate-limit errors, raise immediately
            raise
    
    raise Exception(f"Function failed after {max_retries} retries")


def format_datetime(dt_str: str) -> str:
    """Format datetime string for display"""
    try:
        dt = datetime.fromisoformat(dt_str)
        return dt.strftime("%B %d, %Y at %I:%M %p")
    except:
        return dt_str


def parse_date(date_str: str) -> Optional[str]:
    """Parse various date formats to YYYY-MM-DD"""
    from datetime import datetime
    
    formats = [
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%m-%d-%Y",
        "%d/%m/%Y",
        "%B %d, %Y",
        "%b %d, %Y",
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime("%Y-%m-%d")
        except:
            continue
    
    return None


def parse_time(time_str: str) -> Optional[str]:
    """Parse various time formats to HH:MM"""
    from datetime import datetime
    
    formats = [
        "%H:%M",
        "%I:%M %p",
        "%I:%M%p",
        "%H:%M:%S",
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(time_str, fmt)
            return dt.strftime("%H:%M")
        except:
            continue
    
    return None

