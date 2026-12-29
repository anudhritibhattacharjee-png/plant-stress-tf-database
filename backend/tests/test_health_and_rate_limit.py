import ipaddress

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import sessionmaker

from backend.app.config import Settings
from backend.app.database import Base, get_db
from backend.app.main import create_app
from backend.app.models import Plant, TFFamily, TranscriptionFactor
from backend.app.rate_limit import client_identifier


@pytest.fixture
def isolated_database(tmp_path):
    database_path = tmp_path / "health-test.db"
    engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(bind=engine)
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


@pytest.fixture
def uninitialized_database(tmp_path):
    database_path = tmp_path / "empty-health-test.db"
    engine = create_engine(
        URL.create("sqlite", database=str(database_path)),
        connect_args={"check_same_thread": False},
    )
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()


def build_app(db_dependency, *, api_limit=120, health_limit=240):
    app_settings = Settings(
        _env_file=None,
        ENVIRONMENT="development",
        DEBUG=True,
        DATABASE_URL="sqlite:///:memory:",
        RATE_LIMIT_REQUESTS=api_limit,
        HEALTH_RATE_LIMIT_REQUESTS=health_limit,
        RATE_LIMIT_WINDOW_SECONDS=60,
    )
    app = create_app(app_settings)
    app.dependency_overrides[get_db] = db_dependency
    return app


def session_dependency(session):
    def override():
        yield session

    return override


def test_liveness_succeeds_when_database_dependency_fails():
    def unavailable_database():
        raise RuntimeError("C:\\private\\database\\unavailable.db")

    app = build_app(unavailable_database)
    with TestClient(app) as client:
        response = client.get("/api/health/live")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_succeeds_with_complete_seeded_database(isolated_database):
    family = TFFamily(name="Health test family")
    plant = Plant(display_name="Health test plant", common_name="Health plant")
    isolated_database.add_all([family, plant])
    isolated_database.flush()
    isolated_database.add(
        TranscriptionFactor(
            tf_name="HealthTestTF",
            family_id=family.id,
            plant_id=plant.id,
        )
    )
    isolated_database.commit()

    app = build_app(session_dependency(isolated_database))
    with TestClient(app) as client:
        response = client.get("/api/health/ready")

    assert response.status_code == 200
    assert response.json() == {"status": "ready"}


def test_readiness_rejects_empty_uninitialized_database(uninitialized_database):
    app = build_app(session_dependency(uninitialized_database))
    with TestClient(app) as client:
        response = client.get("/api/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Service not ready"}


def test_readiness_rejects_empty_seeded_schema(isolated_database):
    app = build_app(session_dependency(isolated_database))
    with TestClient(app) as client:
        response = client.get("/api/health/ready")

    assert response.status_code == 503
    assert response.json() == {"detail": "Service not ready"}


def test_readiness_hides_database_exception_and_path():
    class UnavailableDatabase:
        def execute(self, statement):
            raise RuntimeError(
                "Unable to open C:\\private\\database\\production.sqlite"
            )

    app = build_app(lambda: UnavailableDatabase())
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 503
    assert response.json() == {"detail": "Service not ready"}
    assert "private" not in response.text
    assert "production.sqlite" not in response.text
    assert "Unable to open" not in response.text


def test_existing_health_path_keeps_success_response_shape(isolated_database):
    family = TFFamily(name="Compatibility test family")
    plant = Plant(display_name="Compatibility plant", common_name="Plant")
    isolated_database.add_all([family, plant])
    isolated_database.flush()
    isolated_database.add(
        TranscriptionFactor(
            tf_name="CompatibilityTF",
            family_id=family.id,
            plant_id=plant.id,
        )
    )
    isolated_database.commit()

    app = build_app(session_dependency(isolated_database))
    with TestClient(app) as client:
        response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "connected"}


def test_anonymous_read_only_api_requests_are_allowed_below_rate_limit(
    isolated_database,
):
    app = build_app(session_dependency(isolated_database), api_limit=2)
    with TestClient(app) as client:
        first = client.get("/api/plants?page=1&page_size=1")
        second = client.get("/api/plants?page=1&page_size=1")

    assert first.status_code == 200
    assert second.status_code == 200
    assert first.json()["items"] == []


def test_api_rate_limit_returns_generic_429_and_retry_after(isolated_database):
    app = build_app(session_dependency(isolated_database), api_limit=1)
    with TestClient(app) as client:
        assert client.get("/api/plants").status_code == 200
        response = client.get("/api/plants")

    assert response.status_code == 429
    assert 1 <= int(response.headers["retry-after"]) <= 60
    assert response.json() == {"detail": "Rate limit exceeded. Retry later."}


def test_health_checks_have_a_separate_higher_rate_limit(isolated_database):
    app = build_app(
        session_dependency(isolated_database),
        api_limit=1,
        health_limit=2,
    )
    with TestClient(app) as client:
        first = client.get("/api/health/live")
        second = client.get("/api/health/live")
        third = client.get("/api/health/live")

    assert first.status_code == 200
    assert second.status_code == 200
    assert third.status_code == 429
    assert "retry-after" in third.headers


def test_preflight_requests_do_not_consume_api_rate_limit(isolated_database):
    app = build_app(session_dependency(isolated_database), api_limit=1)
    with TestClient(app) as client:
        responses = [
            client.options(
                "/api/plants",
                headers={
                    "Origin": "http://127.0.0.1:4173",
                    "Access-Control-Request-Method": "GET",
                },
            )
            for _ in range(2)
        ]

    assert [response.status_code for response in responses] == [200, 200]


def test_forwarded_ip_is_ignored_unless_peer_is_trusted():
    scope = {
        "client": ("192.0.2.10", 1234),
        "headers": [(b"x-forwarded-for", b"198.51.100.55")],
    }

    assert client_identifier(
        scope, [ipaddress.ip_network("10.0.0.0/8")]
    ) == "192.0.2.10"


def test_trusted_proxy_chain_uses_first_untrusted_address():
    scope = {
        "client": ("10.0.0.2", 1234),
        "headers": [
            (b"x-forwarded-for", b"203.0.113.99, 198.51.100.2, 10.0.0.1")
        ],
    }

    assert client_identifier(
        scope, [ipaddress.ip_network("10.0.0.0/8")]
    ) == "198.51.100.2"


def test_client_identifier_falls_back_to_peer_when_no_trusted_proxies():
    scope = {
        "client": ("198.51.100.77", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.99")],
    }

    assert client_identifier(scope, ()) == "198.51.100.77"


def test_client_identifier_uses_authenticated_client_when_present():
    scope = {
        "client": ("198.51.100.77", 1234),
        "headers": [(b"x-forwarded-for", b"203.0.113.99")],
        "authenticated_client": "2001:db8::1",
    }

    assert client_identifier(scope, ()) == "2001:db8::1"
