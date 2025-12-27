"""
Performance Monitoring Utilities

Performance tracking and optimization utilities.
"""

import functools
import logging
import time
from typing import Callable, Any

logger = logging.getLogger(__name__)


def performance_monitor(operation_name: str):
    """
    Decorator for monitoring function performance.

    Args:
        operation_name: Name of the operation being monitored
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def async_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            try:
                result = await func(*args, **kwargs)
                end_time = time.time()
                duration = end_time - start_time

                logger.info(
                    f"Performance: {operation_name}",
                    extra={
                        "operation": operation_name,
                        "duration_ms": round(duration * 1000, 2),
                        "status": "success"
                    }
                )

                return result

            except Exception as e:
                end_time = time.time()
                duration = end_time - start_time

                logger.error(
                    f"Performance: {operation_name} failed",
                    extra={
                        "operation": operation_name,
                        "duration_ms": round(duration * 1000, 2),
                        "status": "error",
                        "error": str(e)
                    }
                )
                raise

        @functools.wraps(func)
        def sync_wrapper(*args, **kwargs) -> Any:
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                end_time = time.time()
                duration = end_time - start_time

                logger.info(
                    f"Performance: {operation_name}",
                    extra={
                        "operation": operation_name,
                        "duration_ms": round(duration * 1000, 2),
                        "status": "success"
                    }
                )

                return result

            except Exception as e:
                end_time = time.time()
                duration = end_time - start_time

                logger.error(
                    f"Performance: {operation_name} failed",
                    extra={
                        "operation": operation_name,
                        "duration_ms": round(duration * 1000, 2),
                        "status": "error",
                        "error": str(e)
                    }
                )
                raise

        # Return appropriate wrapper based on function type
        if hasattr(func, '__code__') and 'await' in func.__code__.co_names:
            return async_wrapper
        else:
            return sync_wrapper

    return decorator