# Security Remediation Guide

## Project: Ludo
### Date: 2025-12-26
### Security Engineer: security-engineer

---

## Critical Issues (P0) - MUST FIX BEFORE DEPLOYMENT

### 1. Dependency Vulnerabilities (SEC-001)

**Issue:** 74 critical vulnerabilities in Python dependencies

**Files Affected:**
- `src/backend/requirements.txt`
- All Python dependencies

**Remediation:**
```bash
cd src/backend

# Update critical packages
pip install --upgrade \
  aiohttp>=3.12.14 \
  black>=24.3.0 \
  brotli>=1.2.0 \
  cryptography>=44.0.1 \
  fastapi>=0.109.1 \
  filelock>=3.20.1 \
  h11>=0.16.0 \
  idna>=3.7 \
  jinja2>=3.1.6 \
  python-jose>=3.4.0 \
  python-multipart>=0.0.18 \
  requests>=2.32.4

# Update requirements.txt with secure versions
pip freeze > requirements.txt

# Verify no vulnerabilities remain
pip-audit
```

**Frontend:**
```bash
cd src/frontend

# Fix known vulnerabilities
npm audit fix

# If force flag needed for breaking changes:
npm audit fix --force

# Verify fixes
npm audit
```

**Timeline:** Immediate (before any deployment)
**Owner:** Backend Developer + DevOps Engineer

---

### 2. Weak Cryptography (SEC-002)

**Issue:** MD5 hash usage in cache module (HIGH severity)

**Files Affected:**
- `src/backend/utils/cache.py` (lines 38, 67)

**Current Code:**
```python
cache_key = f"{func_name}:{hashlib.md5(args_str.encode()).hexdigest()}"
```

**Remediation:**
```python
# Replace MD5 with SHA-256
cache_key = f"{func_name}:{hashlib.sha256(args_str.encode()).hexdigest()}"
```

**Complete Fix:**
```python
# utils/cache.py - Line 38 and 67
import hashlib

def cached(expire_after: int = 300):
    def decorator(func):
        def wrapper(*args, **kwargs):
            if hasattr(wrapper, '_cache'):
                func_name = f"{func.__module__}.{func.__qualname__}"
                args_str = str(args) + str(kwargs)
                # SECURITY FIX: Replace MD5 with SHA-256
                cache_key = f"{func_name}:{hashlib.sha256(args_str.encode()).hexdigest()}"
                # ... rest of function
```

**Timeline:** Immediate
**Owner:** Backend Developer

---

### 3. Insecure Deserialization (SEC-003)

**Issue:** Pickle usage for cache deserialization (MEDIUM severity)

**Files Affected:**
- `src/backend/services/cache.py` (line 303)

**Current Code:**
```python
# Fallback to pickle
return pickle.loads(serialized)
```

**Remediation:**
```python
# Replace pickle with secure JSON deserialization
import json
from typing import Any

def _deserialize_value(self, serialized: bytes) -> Any:
    """Safely deserialize cached value."""
    try:
        # Try JSON first (secure)
        return json.loads(serialized.decode('utf-8'))
    except (json.JSONDecodeError, UnicodeDecodeError):
        # For backwards compatibility, log and raise error
        logger.warning("Found pickle-serialized data in cache, rejecting for security")
        raise ValueError("Insecure serialization format detected")
```

**Migration Strategy:**
1. Update serialization to use JSON
2. Clear existing cache (to remove pickle data)
3. Update deserialization logic

**Timeline:** Immediate
**Owner:** Backend Developer

---

### 4. Authentication Stub (SEC-004)

**Issue:** Production deployment with development authentication stub

**Files Affected:**
- `src/backend/services/auth_service.py` (entire file)
- `src/backend/services/auth.py` (entire file)

**Current Issues:**
- Hardcoded token validation
- No password hashing (plain text with prefix)
- No JWT signature verification
- In-memory user storage

**Remediation:**

**Step 1: Implement proper JWT handling**
```python
# services/auth.py - Replace stub implementation
import jwt
from datetime import datetime, timedelta
from passlib.context import CryptContext
import os

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT configuration
SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-here")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

def create_access_token(data: dict, expires_delta: timedelta = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise InvalidTokenError("Invalid token")
        return user_id
    except jwt.PyJWTError:
        raise InvalidTokenError("Invalid token")

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)
```

**Step 2: Update requirements.txt**
```txt
# Add to requirements.txt
PyJWT==2.8.0
passlib[bcrypt]==1.7.4
```

**Step 3: Environment Configuration**
```bash
# .env file
JWT_SECRET_KEY=your-very-secure-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7
```

**Timeline:** Immediate (2-3 days implementation)
**Owner:** Backend Developer + Security Engineer review

---

### 5. Rate Limiting Production Implementation (SEC-005)

**Issue:** Basic in-memory rate limiting not suitable for production

**Files Affected:**
- `src/backend/middleware/auth.py` (RateLimitingAuthMiddleware)
- `src/backend/middleware/rate_limit.py`

**Current Issues:**
- In-memory storage (doesn't scale)
- No distributed rate limiting
- Basic sliding window implementation

**Remediation:**

**Step 1: Implement Redis-based rate limiting**
```python
# middleware/rate_limit.py - Enhanced implementation
import redis
import time
import json
from typing import Dict, Optional

class RedisRateLimiter:
    def __init__(self, redis_url: str = "redis://localhost:6379"):
        self.redis_client = redis.from_url(redis_url, decode_responses=True)
        self.window_size = 60  # 1 minute
        self.limits = {
            "authenticated": 100,
            "unauthenticated": 20,
            "auth_endpoints": 10  # Lower limit for login/register
        }

    async def check_rate_limit(
        self,
        key: str,
        limit: int,
        window: int = None
    ) -> tuple[bool, Dict[str, int]]:
        """Check if request should be rate limited."""
        window = window or self.window_size
        current_time = int(time.time())
        window_start = current_time - window

        pipe = self.redis_client.pipeline()

        # Remove old entries
        pipe.zremrangebyscore(key, 0, window_start)

        # Count current requests
        pipe.zcard(key)

        # Add current request
        pipe.zadd(key, {str(current_time): current_time})

        # Set expiry
        pipe.expire(key, window + 1)

        results = pipe.execute()
        current_count = results[1]

        headers = {
            "X-RateLimit-Limit": limit,
            "X-RateLimit-Remaining": max(0, limit - current_count),
            "X-RateLimit-Reset": current_time + window
        }

        return current_count >= limit, headers
```

**Step 2: Update middleware**
```python
# middleware/auth.py - Update to use Redis rate limiter
from .rate_limit import RedisRateLimiter

class AuthenticationMiddleware(BaseHTTPMiddleware):
    def __init__(self, app):
        super().__init__(app)
        self.rate_limiter = RedisRateLimiter()
        # ... rest of implementation
```

**Timeline:** Immediate (1-2 days implementation)
**Owner:** Backend Developer + DevOps Engineer

---

## High Priority Issues (P1) - BEFORE PRODUCTION

### 6. Frontend Dependency Updates (SEC-012)

**Issue:** 6 moderate vulnerabilities in frontend dependencies

**Files Affected:**
- `src/frontend/package.json`
- Frontend dependencies

**Remediation:**
```bash
cd src/frontend

# Update vulnerable packages
npm update esbuild vite vitest @vitest/ui @vitest/coverage-v8

# Verify security
npm audit

# If force update needed:
npm audit fix --force

# Update package.json with secure versions
```

**Timeline:** Before production deployment
**Owner:** Frontend Developer

---

### 7. Security Headers Implementation (SEC-007)

**Issue:** Missing critical security headers (CSP, HSTS)

**Files Affected:**
- `src/backend/middleware/auth.py` (security headers function)

**Current Implementation:**
```python
def _add_security_headers(self, response: Response):
    response.headers.update({
        "X-Content-Type-Options": "nosniff",
        "X-Frame-Options": "DENY",
        "X-XSS-Protection": "1; mode=block",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "Content-Security-Policy": "default-src 'self'; ..."  # Basic CSP
    })
```

**Enhanced Implementation:**
```python
def _add_security_headers(self, response: Response):
    """Add comprehensive security headers."""
    response.headers.update({
        # Prevent MIME sniffing
        "X-Content-Type-Options": "nosniff",

        # Prevent clickjacking
        "X-Frame-Options": "DENY",

        # XSS protection
        "X-XSS-Protection": "1; mode=block",

        # Referrer policy
        "Referrer-Policy": "strict-origin-when-cross-origin",

        # HSTS (HTTPS only)
        "Strict-Transport-Security": "max-age=31536000; includeSubDomains; preload",

        # Enhanced CSP
        "Content-Security-Policy": (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "connect-src 'self'; "
            "font-src 'self'; "
            "object-src 'none'; "
            "media-src 'self'; "
            "frame-src 'none'; "
            "base-uri 'self'; "
            "form-action 'self'"
        ),

        # Permissions policy
        "Permissions-Policy": "geolocation=(), microphone=(), camera=()"
    })
```

**Timeline:** Before production
**Owner:** Backend Developer

---

### 8. Secrets Management (SEC-008)

**Issue:** No production secrets management

**Current State:**
- Only example .env files
- No secrets validation
- No key rotation

**Remediation:**

**Step 1: Environment Configuration**
```bash
# .env.production
JWT_SECRET_KEY=<generate-strong-secret-key>
DATABASE_URL=<production-database-url>
REDIS_URL=<production-redis-url>
CORS_ORIGINS=<production-frontend-domains>

# Generate strong JWT secret
python -c "import secrets; print(secrets.token_urlsafe(64))"
```

**Step 2: Secrets Validation**
```python
# config.py - Add secrets validation
import os
import secrets

def validate_secrets():
    """Validate production secrets are properly configured."""
    required_secrets = [
        "JWT_SECRET_KEY",
        "DATABASE_URL",
        "REDIS_URL"
    ]

    missing_secrets = []
    weak_secrets = []

    for secret in required_secrets:
        value = os.getenv(secret)
        if not value:
            missing_secrets.append(secret)
        elif secret == "JWT_SECRET_KEY" and len(value) < 32:
            weak_secrets.append(f"{secret} (too short)")

    if missing_secrets:
        raise ValueError(f"Missing required secrets: {', '.join(missing_secrets)}")

    if weak_secrets:
        raise ValueError(f"Weak secrets detected: {', '.join(weak_secrets)}")

# Call on startup in production
if os.getenv("ENVIRONMENT") == "production":
    validate_secrets()
```

**Timeline:** Before production
**Owner:** DevOps Engineer + Backend Developer

---

## Medium Priority Issues (P2) - FUTURE IMPROVEMENTS

### 9. Network Binding Configuration (SEC-010)

**Issue:** Server binds to all interfaces (0.0.0.0)

**Files Affected:**
- `src/backend/main.py`

**Current:**
```python
uvicorn.run("main:app", host="0.0.0.0", port=settings.PORT)
```

**Remediation:**
```python
# Use specific interface binding
HOST = os.getenv("HOST", "127.0.0.1")  # Default to localhost
uvicorn.run("main:app", host=HOST, port=settings.PORT)
```

**Timeline:** Future improvement
**Owner:** DevOps Engineer

---

### 10. Enhanced Logging (SEC-009)

**Issue:** Missing security event logging

**Remediation:**
```python
# utils/security_logger.py
import logging
from datetime import datetime

security_logger = logging.getLogger("security")

def log_security_event(event_type: str, user_id: str = None, details: dict = None):
    """Log security events for monitoring."""
    security_logger.info(
        f"Security Event: {event_type}",
        extra={
            "event_type": event_type,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "details": details or {}
        }
    )

# Usage examples:
# log_security_event("login_attempt", user_id="123", details={"ip": "1.2.3.4"})
# log_security_event("rate_limit_exceeded", details={"ip": "1.2.3.4", "endpoint": "/api/login"})
```

**Timeline:** Future improvement
**Owner:** Backend Developer

---

## Verification Steps

### After Critical Fixes (P0)

1. **Dependency Scan**
   ```bash
   pip-audit  # Should show 0 vulnerabilities
   npm audit  # Should show 0 vulnerabilities
   ```

2. **SAST Scan**
   ```bash
   bandit -r src/backend  # Should show no HIGH/CRITICAL issues
   ```

3. **Authentication Test**
   ```bash
   # Test JWT creation and validation
   python -c "
   from services.auth import create_access_token, verify_token
   token = create_access_token({'sub': 'test'})
   print('Token created and verified successfully')
   "
   ```

4. **Rate Limiting Test**
   ```bash
   # Test rate limiting with curl
   for i in {1..25}; do curl -s http://localhost:8000/api/v1/auth/login; done
   # Should receive 429 after limit exceeded
   ```

### Before Production Deployment

1. **Security Headers Test**
   ```bash
   curl -I https://your-app.com/ | grep -E "(Strict-Transport-Security|Content-Security-Policy)"
   ```

2. **SSL/TLS Configuration**
   ```bash
   nmap --script ssl-enum-ciphers -p 443 your-app.com
   ```

3. **Penetration Testing**
   - Run OWASP ZAP scan
   - Test authentication endpoints
   - Verify rate limiting
   - Test input validation

---

## Timeline Summary

| Priority | Issue | Timeline | Owner |
|----------|-------|----------|--------|
| P0 | Dependency Updates | Immediate | Backend/Frontend Dev |
| P0 | Weak Cryptography | Immediate | Backend Dev |
| P0 | Pickle Removal | Immediate | Backend Dev |
| P0 | Production Auth | 2-3 days | Backend Dev + Security |
| P0 | Rate Limiting | 1-2 days | Backend + DevOps |
| P1 | Frontend Deps | Before Prod | Frontend Dev |
| P1 | Security Headers | Before Prod | Backend Dev |
| P1 | Secrets Management | Before Prod | DevOps + Backend |
| P2 | Network Binding | Future | DevOps |
| P2 | Enhanced Logging | Future | Backend Dev |

**Total Estimated Time:** 5-7 days for all P0/P1 issues

---

## Contact & Escalation

**Security Engineer:** security-engineer
**For urgent security issues:** Escalate immediately to security team
**For implementation questions:** Consult with development team leads

**Re-scan Required:** After all P0 issues are resolved, re-run complete security validation before proceeding to staging deployment.