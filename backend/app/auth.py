"""
HMAC-SHA256 gateway authentication middleware.

Implements request signing verification for the PhytoStress TF Atlas
gateway architecture. The canonical request format is:

    METHOD
    PATH
    QUERY
    VISITOR_IP
    TIMESTAMP
    NONCE
    BODY_HASH

All requests under the API prefix must present a valid Authorization
header signed by a configured gateway key. Authentication fails closed:
any failure rejects the request with no fallback to direct peer IP.

When no gateway keys are configured (development), the middleware
passes requests through unchanged so existing development behavior is
preserved. Production must configure keys and will enforce auth.

This is a raw ASGI middleware (not BaseHTTPMiddleware) so that the
authenticated visitor IP can be stored directly in the ASGI scope and
propagated to downstream middleware such as the rate limiter.
"""

import hashlib
import hmac
import time
from typing import Any, Awaitable, Callable

from starlette.responses import JSONResponse
from starlette.types import Message, Receive, Scope, Send

from backend.app.config import Settings
from backend.app.nonce_store import NonceStore
from backend.app.rate_limit import InMemoryRateLimiter

AUTH_SCHEME = "PHYTO-GW"
AUTH_HEADER_FIELDS = ("key-id", "ts", "nonce", "sig", "ip")

# Scope key used to pass the authenticated visitor identity to the
# rate limiter downstream.
AUTHENTICATED_CLIENT_SCOPE_KEY = "authenticated_client"


class AuthenticationError(Exception):
    """Raised when request authentication fails."""

    def __init__(self, detail: str, status_code: int = 401) -> None:
        self.detail = detail
        self.status_code = status_code
        super().__init__(detail)


class RequestBodyTooLarge(Exception):
    """Raised when the request body exceeds the configured maximum size."""

    def __init__(self, max_bytes: int) -> None:
        self.max_bytes = max_bytes
        super().__init__(f"Request body exceeds maximum size of {max_bytes} bytes")


def build_canonical_request(
    method: str,
    path: str,
    query: str,
    visitor_ip: str,
    timestamp: str,
    nonce: str,
    body_hash: str,
) -> str:
    """
    Build the canonical request string for HMAC signing.

    Fields are joined with newlines in a fixed order. The method is
    uppercased. The query string is included as-is (already normalized
    by the gateway). No trailing newline is added.

    The same string must be used by the gateway (Cloudflare Worker) and
    the backend for signature verification to match.
    """
    return "\n".join([
        method.upper(),
        path,
        query,
        visitor_ip,
        timestamp,
        nonce,
        body_hash,
    ])


def compute_body_hash(body: bytes) -> str:
    """Compute the lowercase hex SHA-256 digest of a request body."""
    return hashlib.sha256(body).hexdigest()


def _parse_auth_header(header: str) -> dict[str, str]:
    """
    Parse the gateway authorization header.

    Expected format:
        PHYTO-GW key-id={kid},ts={timestamp},nonce={nonce},sig={signature},ip={visitor_ip}

    Returns a dictionary with keys: key_id, timestamp, nonce, signature, visitor_ip.
    Raises ValueError if the header is malformed.
    """
    if not header.startswith(AUTH_SCHEME + " "):
        raise ValueError("Invalid auth scheme")

    payload = header[len(AUTH_SCHEME) + 1:]
    fields: dict[str, str] = {}
    for part in payload.split(","):
        if "=" not in part:
            raise ValueError("Invalid auth header field")
        key, value = part.split("=", 1)
        fields[key.strip()] = value.strip()

    for field in AUTH_HEADER_FIELDS:
        if field not in fields or not fields[field]:
            raise ValueError(f"Missing auth field: {field}")

    return {
        "key_id": fields["key-id"],
        "timestamp": fields["ts"],
        "nonce": fields["nonce"],
        "signature": fields["sig"],
        "visitor_ip": fields["ip"],
    }


async def _read_body(receive: Receive, max_bytes: int) -> bytes:
    """Read the complete request body from the ASGI receive channel.

    Raises RequestBodyTooLarge if the body exceeds max_bytes. The body is
    accumulated incrementally; the size is checked before buffering each
    chunk so that oversized bodies are rejected as early as possible.
    """
    chunks: list[bytes] = []
    total = 0
    more_body = True
    while more_body:
        message: Message = await receive()
        if message["type"] == "http.request":
            chunk = message.get("body", b"")
            total += len(chunk)
            if total > max_bytes:
                raise RequestBodyTooLarge(max_bytes)
            chunks.append(chunk)
            more_body = message.get("more_body", False)
    return b"".join(chunks)


def _make_replay_receive(body: bytes) -> Receive:
    """Create a receive callable that replays the stored body once."""
    async def replay() -> Message:
        return {"type": "http.request", "body": body, "more_body": False}
    return replay


async def _send_json_error(
    scope: Scope, send: Send, status_code: int, detail: str
) -> None:
    """Send a JSON error response directly via the ASGI send channel."""
    response = JSONResponse({"detail": detail}, status_code=status_code)
    await response(
        scope,
        lambda: {"type": "http.request", "body": b"", "more_body": False},
        send,
    )


class HMACAuthMiddleware:
    """
    ASGI middleware that verifies HMAC-SHA256 signed API requests.

    When gateway keys are configured, all requests under the API prefix
    (except OPTIONS preflight, handled by CORS middleware) must present
    a valid Authorization header. Authentication fails closed.

    When no keys are configured (development), the middleware passes
    requests through unchanged.

    The authenticated visitor IP (from the verified signed payload) is
    stored in scope["authenticated_client"] so the rate limiter can use
    it as the per-client identity.
    """

    def __init__(
        self,
        app: Callable[[Scope, Receive, Send], Awaitable[None]],
        settings: Settings,
        nonce_store: NonceStore,
    ) -> None:
        self.app = app
        self.settings = settings
        self.nonce_store = nonce_store
        self._keys: dict[str, str] = {}
        active_id = settings.HMAC_KEY_ID
        active_secret = settings.HMAC_KEY_SECRET
        if active_id and active_secret:
            self._keys[active_id] = active_secret
        prev_id = settings.HMAC_PREVIOUS_KEY_ID
        prev_secret = settings.HMAC_PREVIOUS_KEY_SECRET
        if prev_id and prev_secret:
            self._keys[prev_id] = prev_secret
        # Pre-authentication rate limiter keyed by direct peer IP (C1).
        # Applies only to /api requests without a PHYTO-GW header.
        self._pre_auth_limiter = InMemoryRateLimiter()

    def _is_liveness_path(self, path: str) -> bool:
        """Non-sensitive liveness endpoint exempt from HMAC auth (C2)."""
        prefix = self.settings.API_V1_PREFIX
        return path == f"{prefix}/health/live" or path.startswith(
            f"{prefix}/health/live/"
        )

    def _is_protected_path(self, path: str) -> bool:
        prefix = self.settings.API_V1_PREFIX
        return path == prefix or path.startswith(f"{prefix}/")

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        method = scope.get("method", "")

        # Skip non-API paths
        if not self._is_protected_path(path):
            await self.app(scope, receive, send)
            return

        # C2: Non-sensitive liveness endpoint is exempt from HMAC auth.
        # Returns minimal info without database checks or secrets.
        if self._is_liveness_path(path):
            await self.app(scope, receive, send)
            return

        # Skip OPTIONS preflight (CORS middleware handles it)
        if method == "OPTIONS":
            await self.app(scope, receive, send)
            return

        # If no keys configured, pass through (development mode)
        if not self._keys:
            await self.app(scope, receive, send)
            return

        # --- C1: Pre-authentication rate limiting ---
        # Rate-limit /api requests WITHOUT a PHYTO-GW Authorization header
        # by direct peer IP. Does not trust X-Forwarded-For or any forwarded
        # header before authentication. Requests WITH a PHYTO-GW header skip
        # this limiter (they go through HMAC verification and the existing
        # authenticated rate limiter downstream).
        headers = dict(scope.get("headers", ()))
        has_auth_header = b"authorization" in headers and headers[b"authorization"]
        if not has_auth_header:
            peer = scope.get("client")
            peer_ip = peer[0] if peer else "unknown"
            allowed, retry_after = self._pre_auth_limiter.allow(
                ("pre_auth", peer_ip),
                limit=self.settings.PRE_AUTH_RATE_LIMIT_REQUESTS,
                window_seconds=self.settings.PRE_AUTH_RATE_LIMIT_WINDOW_SECONDS,
                now=time.time(),
            )
            if not allowed:
                response = JSONResponse(
                    {"detail": "Too many unauthenticated requests. Retry later."},
                    status_code=429,
                    headers={"Retry-After": str(retry_after)},
                )
                await response(scope, receive, send)
                return

        # --- Authentication required ---

        # Read authorization header from scope headers
        headers = dict(scope.get("headers", []))
        auth_header_raw = headers.get(b"authorization", b"")
        try:
            auth_header = auth_header_raw.decode("ascii")
        except UnicodeDecodeError:
            await _send_json_error(scope, send, 401, "Invalid authentication header")
            return

        if not auth_header:
            await _send_json_error(scope, send, 401, "Authentication required")
            return

        try:
            parts = _parse_auth_header(auth_header)
        except ValueError:
            await _send_json_error(scope, send, 401, "Invalid authentication header")
            return

        key_id = parts["key_id"]
        timestamp_str = parts["timestamp"]
        nonce = parts["nonce"]
        signature = parts["signature"]
        visitor_ip = parts["visitor_ip"]

        # Validate key identifier
        secret = self._keys.get(key_id)
        if secret is None:
            await _send_json_error(scope, send, 401, "Unknown key identifier")
            return

        # Validate timestamp
        try:
            timestamp = int(timestamp_str)
        except ValueError:
            await _send_json_error(scope, send, 401, "Invalid timestamp")
            return

        now = int(time.time())
        skew = self.settings.HMAC_TIMESTAMP_SKEW_SECONDS
        if abs(now - timestamp) > skew:
            await _send_json_error(
                scope, send, 401, "Timestamp outside allowed window"
            )
            return

        # Read request body and compute hash (C3: enforce size limit)
        try:
            body = await _read_body(receive, self.settings.MAX_REQUEST_BODY_BYTES)
        except RequestBodyTooLarge:
            await _send_json_error(
                scope, send, 413, "Request body too large"
            )
            return
        body_hash = compute_body_hash(body)

        # Build canonical request
        query_scope = scope.get("query_string", b"")
        if isinstance(query_scope, bytes):
            try:
                query = query_scope.decode("utf-8")
            except UnicodeDecodeError:
                await _send_json_error(scope, send, 401, "Invalid query string")
                return
        else:
            query = str(query_scope)
        canonical = build_canonical_request(
            method,
            path,
            query,
            visitor_ip,
            timestamp_str,
            nonce,
            body_hash,
        )

        # Verify signature with constant-time comparison
        expected_sig = hmac.new(
            secret.encode("utf-8"),
            canonical.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        if not hmac.compare_digest(signature, expected_sig):
            await _send_json_error(scope, send, 401, "Invalid signature")
            return

        # Record nonce for replay protection (fail closed if store unavailable)
        try:
            accepted = self.nonce_store.record_nonce(nonce, skew)
        except Exception:
            await _send_json_error(
                scope, send, 503, "Authentication service unavailable"
            )
            return
        if not accepted:
            await _send_json_error(scope, send, 401, "Nonce already used")
            return

        # Store authenticated visitor IP in scope for rate limiter
        scope[AUTHENTICATED_CLIENT_SCOPE_KEY] = visitor_ip

        # Replay the request body for downstream handlers
        replay_receive = _make_replay_receive(body)

        await self.app(scope, replay_receive, send)
