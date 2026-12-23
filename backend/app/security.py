"""ARFEZ AI v7.1 — API Security Layer (Bearer Auth, RBAC, CORS Allowlist, Rate Limiting).

Security principles:
  - Zero hardcoded secrets; all tokens loaded strictly from environment variables.
  - Constant-time token comparison via hmac.compare_digest.
  - Fail-closed in shadow/production: missing tokens return 503 AUTH_NOT_CONFIGURED.
  - Explicit CORS origin allowlist (default: localhost:3000 / 127.0.0.1:3000; NO wildcard '*').
  - Thread-safe per-IP sliding-window rate limiter.
  - /api/health stays accessible for liveness/readiness probes (no secrets exposed).
"""
from __future__ import annotations

import hmac
import os
import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, Optional, Tuple

PRODUCTION_LIKE_ENVS = frozenset({"production", "prod", "shadow"})
DEFAULT_ALLOWED_ORIGINS = ("http://localhost:3000", "http://127.0.0.1:3000")
MAX_REQUEST_BODY_BYTES = 2 * 1024 * 1024  # 2 MiB

ROLE_RANK: Dict[str, int] = {
    "PUBLIC": 0,
    "READER": 1,
    "OPERATOR": 2,
    "ADMIN": 3,
}


@dataclass(frozen=True)
class SecurityConfig:
    env: str
    read_token: Optional[str]
    api_token: Optional[str]
    admin_token: Optional[str]
    allowed_origins: Tuple[str, ...]
    rate_limit_per_min: int

    @property
    def is_production_like(self) -> bool:
        return self.env in PRODUCTION_LIKE_ENVS

    @property
    def auth_configured(self) -> bool:
        return bool(self.read_token or self.api_token or self.admin_token)

    def resolve_cors_origin(self, request_origin: Optional[str]) -> Optional[str]:
        if not request_origin:
            return None
        origin = request_origin.strip()
        if origin in self.allowed_origins:
            return origin
        return None


def load_security_config(
    *,
    env: Optional[str] = None,
    read_token: Optional[str] = None,
    api_token: Optional[str] = None,
    admin_token: Optional[str] = None,
    allowed_origins: Optional[str] = None,
    rate_limit_per_min: Optional[int] = None,
) -> SecurityConfig:
    eff_env = (env if env is not None else os.environ.get("ARFEZ_ENV", "development")).strip().lower() or "development"
    eff_read = (read_token if read_token is not None else os.environ.get("ARFEZ_READ_TOKEN", "")).strip() or None
    eff_api = (api_token if api_token is not None else os.environ.get("ARFEZ_API_TOKEN", "")).strip() or None
    eff_admin = (admin_token if admin_token is not None else os.environ.get("ARFEZ_ADMIN_TOKEN", "")).strip() or None

    raw_origins = allowed_origins if allowed_origins is not None else os.environ.get("ARFEZ_ALLOWED_ORIGINS", "")
    parsed = tuple(
        o.strip().rstrip("/")
        for o in raw_origins.split(",")
        if o.strip() and o.strip() != "*"
    )
    eff_origins = parsed if parsed else DEFAULT_ALLOWED_ORIGINS

    if rate_limit_per_min is not None:
        eff_rate = int(rate_limit_per_min)
    else:
        raw_rate = os.environ.get("ARFEZ_RATE_LIMIT_PER_MIN", "120").strip()
        try:
            eff_rate = int(raw_rate)
        except ValueError:
            eff_rate = 120
    eff_rate = max(1, min(eff_rate, 10000))

    return SecurityConfig(
        env=eff_env,
        read_token=eff_read,
        api_token=eff_api,
        admin_token=eff_admin,
        allowed_origins=eff_origins,
        rate_limit_per_min=eff_rate,
    )


def required_role_for_route(method: str, path: str) -> str:
    m = method.upper()
    if m == "OPTIONS" or (m == "GET" and path == "/api/health"):
        return "PUBLIC"
    if m == "GET":
        return "READER"
    if path in ("/api/risk/kill-switch", "/api/gates/paper-status", "/api/ops/halt/clear"):
        return "ADMIN"
    return "OPERATOR"


def _extract_bearer_token(authorization_header: Optional[str]) -> Optional[str]:
    if not authorization_header:
        return None
    parts = authorization_header.strip().split(" ", 1)
    if len(parts) != 2 or parts[0].lower() != "bearer":
        return None
    token = parts[1].strip()
    return token or None


def authenticate_and_authorize(
    config: SecurityConfig,
    method: str,
    path: str,
    authorization_header: Optional[str],
) -> Tuple[bool, int, str, str]:
    """Returns (allowed, http_status, role_or_error_code, detail)."""
    req_role = required_role_for_route(method, path)
    if req_role == "PUBLIC":
        return True, 200, "PUBLIC", "Public endpoint"

    if not config.auth_configured:
        if config.is_production_like:
            return (
                False,
                503,
                "AUTH_NOT_CONFIGURED",
                f"DEGRADED_HALT: ARFEZ_API_TOKEN / ARFEZ_ADMIN_TOKEN must be set in ARFEZ_ENV={config.env}.",
            )
        # Explicit local dev/test convenience when zero tokens are configured
        return True, 200, "DEV_UNAUTHENTICATED", "No auth tokens configured in local dev/test mode"

    presented = _extract_bearer_token(authorization_header)
    if not presented:
        return False, 401, "UNAUTHORIZED", "Missing or malformed Authorization: Bearer token"

    granted_role: Optional[str] = None
    if config.admin_token and hmac.compare_digest(presented, config.admin_token):
        granted_role = "ADMIN"
    elif config.api_token and hmac.compare_digest(presented, config.api_token):
        granted_role = "OPERATOR"
    elif config.read_token and hmac.compare_digest(presented, config.read_token):
        granted_role = "READER"

    if granted_role is None:
        return False, 401, "UNAUTHORIZED", "Invalid bearer token"

    if ROLE_RANK[granted_role] < ROLE_RANK[req_role]:
        return (
            False,
            403,
            "FORBIDDEN",
            f"Role '{granted_role}' lacks required permission '{req_role}' for {method} {path}",
        )
    return True, 200, granted_role, "OK"


class SlidingWindowRateLimiter:
    """Thread-safe per-IP 60-second sliding-window rate limiter."""

    def __init__(self, limit_per_minute: int, window_seconds: float = 60.0) -> None:
        self._limit = max(1, int(limit_per_minute))
        self._window = float(window_seconds)
        self._lock = threading.Lock()
        self._buckets: Dict[str, Deque[float]] = {}

    def allow(self, client_key: str, now_monotonic: Optional[float] = None) -> Tuple[bool, int]:
        now = time.monotonic() if now_monotonic is None else float(now_monotonic)
        cutoff = now - self._window
        with self._lock:
            dq = self._buckets.get(client_key)
            if dq is None:
                dq = deque()
                self._buckets[client_key] = dq
            while dq and dq[0] <= cutoff:
                dq.popleft()
            if len(dq) >= self._limit:
                retry_after = max(1, int(self._window - (now - dq[0])) + 1)
                return False, retry_after
            dq.append(now)
            return True, 0
