import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from backend.app.config import DEVELOPMENT_CORS_ORIGINS, Settings
from backend.app.main import create_app


@pytest.fixture
def clean_config_environment(monkeypatch):
    for name in (
        "ENVIRONMENT",
        "DEBUG",
        "DATABASE_URL",
        "CORS_ORIGINS",
        "API_V1_PREFIX",
        "TRUSTED_PROXY_CIDRS",
        "RATE_LIMIT_REQUESTS",
        "RATE_LIMIT_WINDOW_SECONDS",
        "HEALTH_RATE_LIMIT_REQUESTS",
    ):
        monkeypatch.delenv(name, raising=False)


def make_settings(clean_config_environment, **values):
    return Settings(_env_file=None, **values)


def production_settings(**values):
    settings = {
        "ENVIRONMENT": "production",
        "DEBUG": False,
        "DATABASE_URL": "sqlite:////var/lib/phytostress/phytostress.db",
        "CORS_ORIGINS": "https://atlas.example.invalid",
        "TRUSTED_PROXY_CIDRS": "10.0.0.0/8",
        "HMAC_KEY_ID": "test-key-id",
        "HMAC_KEY_SECRET": "test-key-secret",
        "HMAC_NONCE_STORE_URL": "redis://localhost:6379/0",
    }
    settings.update(values)
    return Settings(_env_file=None, **settings)


def test_development_cors_uses_explicit_local_origins(clean_config_environment):
    settings = make_settings(clean_config_environment)

    assert settings.ENVIRONMENT == "development"
    assert set(DEVELOPMENT_CORS_ORIGINS).issubset(settings.allowed_cors_origins)
    assert "http://127.0.0.1:4173" in settings.allowed_cors_origins
    assert "*" not in settings.allowed_cors_origins


def test_production_requires_explicit_cors_origins(clean_config_environment):
    with pytest.raises(ValidationError, match="CORS_ORIGINS is required"):
        make_settings(
            clean_config_environment,
            ENVIRONMENT="production",
            DEBUG=False,
            DATABASE_URL="sqlite:////var/lib/phytostress/phytostress.db",
        )


def test_production_uses_only_configured_trusted_origins(clean_config_environment):
    settings = make_settings(
        clean_config_environment,
        ENVIRONMENT="production",
        DEBUG=False,
        DATABASE_URL="sqlite:////var/lib/phytostress/phytostress.db",
        CORS_ORIGINS="https://atlas.example.invalid,https://admin.example.invalid",
        TRUSTED_PROXY_CIDRS="10.0.0.0/8",
        HMAC_KEY_ID="test-key-id",
        HMAC_KEY_SECRET="test-key-secret",
        HMAC_NONCE_STORE_URL="redis://localhost:6379/0",
    )

    assert settings.allowed_cors_origins == [
        "https://atlas.example.invalid",
        "https://admin.example.invalid",
    ]


@pytest.mark.parametrize(
    "origin",
    [
        "*",
        "https://*.example.invalid",
        "https://atlas.example.invalid/path",
        "https://atlas.example.invalid/",
        "ftp://atlas.example.invalid",
        "https://user:password@atlas.example.invalid",
        "https://atlas.example.invalid:99999",
    ],
)
def test_invalid_origins_are_rejected(clean_config_environment, origin):
    with pytest.raises(ValidationError):
        make_settings(
            clean_config_environment,
            ENVIRONMENT="production",
            DEBUG=False,
            DATABASE_URL="sqlite:////var/lib/phytostress/phytostress.db",
            CORS_ORIGINS=origin,
        )


def test_production_rejects_debug_mode_and_implicit_database_url(
    clean_config_environment,
):
    with pytest.raises(ValidationError, match="DEBUG must be false"):
        make_settings(
            clean_config_environment,
            ENVIRONMENT="production",
            DEBUG=True,
            DATABASE_URL="sqlite:////var/lib/phytostress/phytostress.db",
            CORS_ORIGINS="https://atlas.example.invalid",
        )

    with pytest.raises(ValidationError, match="DATABASE_URL must be explicitly"):
        make_settings(
            clean_config_environment,
            ENVIRONMENT="production",
            DEBUG=False,
            CORS_ORIGINS="https://atlas.example.invalid",
            TRUSTED_PROXY_CIDRS="10.0.0.0/8",
        )


def test_production_allows_empty_trusted_proxy_cidrs(clean_config_environment):
    # Production must start even when TRUSTED_PROXY_CIDRS is unset; the app
    # falls back to direct peer IP rate limiting and does not trust forwarded
    # headers unless a trusted proxy network is configured.
    settings = make_settings(
        clean_config_environment,
        ENVIRONMENT="production",
        DEBUG=False,
        DATABASE_URL="sqlite:////var/lib/phytostress/phytostress.db",
        CORS_ORIGINS="https://atlas.example.invalid",
        HMAC_KEY_ID="test-key-id",
        HMAC_KEY_SECRET="test-key-secret",
        HMAC_NONCE_STORE_URL="redis://localhost:6379/0",
    )
    assert settings.ENVIRONMENT == "production"
    assert settings.TRUSTED_PROXY_CIDRS is None
    assert settings.trusted_proxy_networks == ()


def test_production_cors_allows_exact_origin_without_credentials(
    clean_config_environment,
):
    app = create_app(production_settings())
    with TestClient(app) as client:
        response = client.options(
            "/api/health",
            headers={
                "Origin": "https://atlas.example.invalid",
                "Access-Control-Request-Method": "GET",
                "Access-Control-Request-Headers": "accept",
            },
        )

    assert response.status_code == 200
    assert (
        response.headers["access-control-allow-origin"]
        == "https://atlas.example.invalid"
    )
    assert response.headers["access-control-allow-methods"] == "GET"
    assert "access-control-allow-credentials" not in response.headers


def test_production_cors_rejects_untrusted_origin(clean_config_environment):
    app = create_app(production_settings())
    with TestClient(app) as client:
        response = client.options(
            "/api/health",
            headers={
                "Origin": "https://untrusted.example.invalid",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_production_cors_rejects_methods_outside_get(clean_config_environment):
    app = create_app(production_settings())
    with TestClient(app) as client:
        response = client.options(
            "/api/health",
            headers={
                "Origin": "https://atlas.example.invalid",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 400


def test_trusted_proxy_cidrs_are_validated(clean_config_environment):
    settings = make_settings(
        clean_config_environment,
        TRUSTED_PROXY_CIDRS="10.0.0.0/8,2001:db8::/32",
    )
    assert len(settings.trusted_proxy_networks) == 2

    with pytest.raises(ValidationError, match="valid IP networks"):
        make_settings(clean_config_environment, TRUSTED_PROXY_CIDRS="not-a-network")
