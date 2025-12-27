"""
Performance Monitoring Middleware

Request/response performance monitoring and optimization.
"""

import logging
import time
from typing import Dict, Any

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

logger = logging.getLogger(__name__)


class PerformanceMiddleware(BaseHTTPMiddleware):
    """
    Performance monitoring middleware.

    Features:
    - Request/response timing
    - Performance logging
    - Slow query detection
    - Memory usage monitoring
    - Request size monitoring
    """

    def __init__(self, app):
        super().__init__(app)
        self.slow_request_threshold = 1.0  # 1 second
        self.max_request_size = 10 * 1024 * 1024  # 10MB

    async def dispatch(self, request: Request, call_next) -> Response:
        """Monitor request performance."""
        start_time = time.time()
        request_size = self._get_request_size(request)

        # Check request size
        if request_size > self.max_request_size:
            logger.warning(
                "Large request detected",
                extra={
                    "event": "large_request",
                    "path": request.url.path,
                    "size_mb": round(request_size / 1024 / 1024, 2),
                    "client_ip": self._get_client_ip(request)
                }
            )

        # Add performance tracking to request
        request.state.start_time = start_time
        request.state.request_size = request_size

        try:
            # Process request
            response = await call_next(request)

            # Calculate metrics
            processing_time = time.time() - start_time
            response_size = self._get_response_size(response)

            # Add performance headers
            response.headers["X-Response-Time"] = f"{processing_time:.3f}s"
            response.headers["X-Request-Size"] = str(request_size)
            response.headers["X-Response-Size"] = str(response_size)

            # Log performance metrics
            self._log_performance_metrics(
                request=request,
                response=response,
                processing_time=processing_time,
                request_size=request_size,
                response_size=response_size
            )

            # Check for slow requests
            if processing_time > self.slow_request_threshold:
                self._log_slow_request(request, processing_time)

            return response

        except Exception as e:
            # Log error with timing
            processing_time = time.time() - start_time
            logger.error(
                "Request processing failed",
                extra={
                    "event": "request_error",
                    "path": request.url.path,
                    "method": request.method,
                    "processing_time": processing_time,
                    "error": str(e)
                },
                exc_info=True
            )
            raise

    def _get_client_ip(self, request: Request) -> str:
        """Get client IP address."""
        forwarded_for = request.headers.get("X-Forwarded-For")
        if forwarded_for:
            return forwarded_for.split(",")[0].strip()

        real_ip = request.headers.get("X-Real-IP")
        if real_ip:
            return real_ip.strip()

        return request.client.host if request.client else "unknown"

    def _get_request_size(self, request: Request) -> int:
        """Estimate request size."""
        size = 0

        # Headers size
        for name, value in request.headers.items():
            size += len(name) + len(value) + 4  # ": " + "\r\n"

        # Content length if available
        content_length = request.headers.get("content-length")
        if content_length:
            try:
                size += int(content_length)
            except ValueError:
                pass

        # URL and method size
        size += len(str(request.url))
        size += len(request.method)

        return size

    def _get_response_size(self, response: Response) -> int:
        """Estimate response size."""
        size = 0

        # Headers size
        for name, value in response.headers.items():
            size += len(name) + len(value) + 4

        # Content length if available
        content_length = response.headers.get("content-length")
        if content_length:
            try:
                size += int(content_length)
            except ValueError:
                pass

        return size

    def _log_performance_metrics(
        self,
        request: Request,
        response: Response,
        processing_time: float,
        request_size: int,
        response_size: int
    ):
        """Log detailed performance metrics."""
        logger.info(
            "Request processed",
            extra={
                "event": "request_processed",
                "method": request.method,
                "path": request.url.path,
                "status_code": response.status_code,
                "processing_time_ms": round(processing_time * 1000, 2),
                "request_size_bytes": request_size,
                "response_size_bytes": response_size,
                "client_ip": self._get_client_ip(request),
                "user_agent": request.headers.get("User-Agent", "unknown"),
                "authenticated": getattr(request.state, "authenticated", False),
                "user_id": str(getattr(request.state, "user_id", None))
            }
        )

    def _log_slow_request(self, request: Request, processing_time: float):
        """Log slow requests for optimization."""
        logger.warning(
            "Slow request detected",
            extra={
                "event": "slow_request",
                "method": request.method,
                "path": request.url.path,
                "processing_time": processing_time,
                "threshold": self.slow_request_threshold,
                "client_ip": self._get_client_ip(request),
                "query_params": dict(request.query_params)
            }
        )