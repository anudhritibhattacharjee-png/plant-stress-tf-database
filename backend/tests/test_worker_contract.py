"""
Phase 10.45: Worker/backend contract tests.

The canonical string is rebuilt here independently of
backend.app.auth.build_canonical_request so these tests model the Cloudflare
Worker implementation instead of reusing the backend helper. Keys and nonces
are deterministic test values and each test gets an isolated nonce store.
No Cloudflare, Redis, or deployed endpoint is contacted.
"""

import hashlib
import hmac
import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.testclient import TestClient

from backend.app.auth import HMACAuthMiddleware
from backend.app.config import Settings
from backend.app.nonce_store import InMemoryNonceStore, NonceStore
from backend.app.rate_limit import RateLimitMiddleware

KEY_ID = "worker-key"
KEY_SECRET = "worker-key-secret"
PREV_KEY_ID = "worker-prev-key"
PREV_KEY_SECRET = "worker-prev-key-secret"
VISITOR_IP = "203.0.113.10"


def current_timestamp():
    return int(time.time())


def worker_canonical(method, path, query, visitor_ip, timestamp, nonce, body):
    return "\n".join(
        (
            method.upper(),
            path,
            query,
            visitor_ip,
            str(timestamp),
            nonce,
            hashlib.sha256(body).hexdigest(),
        )
    )


def sign(
    method,
    path,
    query,
    visitor_ip,
    timestamp,
    nonce,
    body,
    key_id=KEY_ID,
    secret=KEY_SECRET,
    header_ip=None,
):
    canonical = worker_canonical(
        method, path, query, visitor_ip, timestamp, nonce, body
    )
    signature = hmac.new(
        secret.encode("utf-8"), canonical.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    return (
        f"PHYTO-GW key-id={key_id},ts={timestamp},nonce={nonce},"
        f"sig={signature},ip={header_ip or visitor_ip}"
    )


class FailingNonceStore:
    def record_nonce(self, nonce: str, ttl_seconds: int) -> bool:
        raise RuntimeError("Redis unavailable")

    def close(self) -> None:
        pass


def build_app(nonce_store=None, *, previous_key=False):
    settings = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        DEBUG=True,
        DATABASE_URL="sqlite:///:memory:",
        CORS_ORIGINS="http://localhost:4173",
        HMAC_KEY_ID=KEY_ID,
        HMAC_KEY_SECRET=KEY_SECRET,
        HMAC_PREVIOUS_KEY_ID=PREV_KEY_ID if previous_key else None,
        HMAC_PREVIOUS_KEY_SECRET=PREV_KEY_SECRET if previous_key else None,
        HMAC_TIMESTAMP_SKEW_SECONDS=300,
        HMAC_NONCE_STORE_URL=None,
    )
    app = FastAPI()
    app.add_middleware(
        RateLimitMiddleware,
        api_prefix="/api",
        api_limit=120,
        health_limit=240,
        window_seconds=60,
        trusted_proxy_networks=(),
    )
    app.add_middleware(
        HMACAuthMiddleware,
        settings=settings,
        nonce_store=nonce_store or InMemoryNonceStore(),
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:4173"],
        allow_credentials=False,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.get("/api/plants")
    def list_plants():
        return {"items": []}

    @app.post("/api/plants")
    def create_plant():
        return {"created": True}

    @app.get("/api/health/live")
    def live():
        return {"status": "ok"}

    @app.get("/api/health")
    def ready():
        return {"status": "ready"}

    return app


def test_worker_formatted_get_is_accepted():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "limit=5",
        VISITOR_IP,
        current_timestamp(),
        "nonce-get-0001",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants?limit=5", headers={"authorization": header}
        )
    assert response.status_code == 200


def test_worker_formatted_post_with_body_is_accepted():
    app = build_app()
    body = b'{"name": "CDF3", "stress": "drought"}'
    header = sign(
        "POST",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-post-0001",
        body,
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/plants",
            content=body,
            headers={
                "authorization": header,
                "content-type": "application/json",
            },
        )
    assert response.status_code == 200


def test_worker_formatted_rejects_invalid_signature():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-sig-0001",
        b"",
    )
    fields = dict(
        item.strip().split("=", 1) for item in header.split(",")
    )
    fields["sig"] = ("0" if fields["sig"][0] != "0" else "1") + fields["sig"][1:]
    tampered = ", ".join(f"{key}={value}" for key, value in fields.items())
    with TestClient(app) as client:
        response = client.get(
            "/api/plants", headers={"authorization": tampered}
        )
    assert response.status_code == 401


def test_worker_formatted_rejects_stale_timestamp():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp() - 301,
        "nonce-stale-0001",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants", headers={"authorization": header}
        )
    assert response.status_code == 401


def test_worker_formatted_rejects_replayed_nonce():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-replay-0001",
        b"",
    )
    with TestClient(app) as client:
        first = client.get("/api/plants", headers={"authorization": header})
        second = client.get("/api/plants", headers={"authorization": header})
    assert first.status_code == 200
    assert second.status_code == 401


def test_worker_formatted_rejects_modified_query():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "limit=5",
        VISITOR_IP,
        current_timestamp(),
        "nonce-query-0001",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants?limit=6", headers={"authorization": header}
        )
    assert response.status_code == 401


def test_worker_formatted_rejects_modified_path():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-path-0001",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants/", headers={"authorization": header}
        )
    assert response.status_code == 401


def test_worker_formatted_rejects_altered_visitor_ip():
    app = build_app()
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-ip-0001",
        b"",
        header_ip="203.0.113.99",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants", headers={"authorization": header}
        )
    assert response.status_code == 401


def test_worker_formatted_rejects_altered_body():
    app = build_app()
    header = sign(
        "POST",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-body-0001",
        b'{"name": "CDF3"}',
    )
    with TestClient(app) as client:
        response = client.post(
            "/api/plants",
            content=b'{"name": "TAC1"}',
            headers={
                "authorization": header,
                "content-type": "application/json",
            },
        )
    assert response.status_code == 401


def test_worker_formatted_accepts_previous_rotation_key():
    app = build_app(previous_key=True)
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-rot-0001",
        b"",
        key_id=PREV_KEY_ID,
        secret=PREV_KEY_SECRET,
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants", headers={"authorization": header}
        )
    assert response.status_code == 200


def test_worker_formatted_fails_closed_when_nonce_store_unavailable():
    app = build_app(FailingNonceStore())
    header = sign(
        "GET",
        "/api/plants",
        "",
        VISITOR_IP,
        current_timestamp(),
        "nonce-redis-0001",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            "/api/plants", headers={"authorization": header}
        )
    assert response.status_code == 503
    assert response.json() == {"detail": "Authentication service unavailable"}


def test_worker_formatted_options_preflight_remains_compatible():
    app = build_app()
    with TestClient(app) as client:
        response = client.options(
            "/api/plants",
            headers={
                "Origin": "http://localhost:4173",
                "Access-Control-Request-Method": "GET",
            },
        )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == (
        "http://localhost:4173"
    )


def test_worker_formatted_health_liveness_is_exempt_and_health_requires_auth():
    app = build_app()
    with TestClient(app) as client:
        live = client.get("/api/health/live")
        protected = client.get("/api/health")
    assert live.status_code == 200
    assert live.json() == {"status": "ok"}
    assert protected.status_code == 401


def test_worker_formatted_preserves_query_order_duplicates_and_encoding():
    app = build_app()
    query = "tag=a&tag=B&page=2&q=caf%C3%A9"
    header = sign(
        "GET",
        "/api/plants",
        query,
        VISITOR_IP,
        current_timestamp(),
        "nonce-query-0002",
        b"",
    )
    with TestClient(app) as client:
        response = client.get(
            f"/api/plants?{query}", headers={"authorization": header}
        )
    assert response.status_code == 200