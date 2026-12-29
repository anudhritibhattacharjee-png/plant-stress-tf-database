import ipaddress
import json
from pathlib import Path
from typing import List
from urllib.parse import urlsplit

from pydantic import Field, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import make_url

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_ROOT = BACKEND_DIR.parent
DEFAULT_DATABASE_URL = f"sqlite:///{(PROJECT_ROOT / 'phytostress.db').as_posix()}"
DEFAULT_ALPHAFOLD_ASSET_ROOT = (
    PROJECT_ROOT / "AlphaFold -20261008T053401Z-1-001" / "AlphaFold"
).resolve()
DEVELOPMENT_CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:4173",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:4173",
    "http://127.0.0.1:5173",
]


class Settings(BaseSettings):
    PROJECT_NAME: str = "PhytoStress TF Atlas"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    DATABASE_URL: str = DEFAULT_DATABASE_URL
    ALPHAFOLD_ASSET_ROOT: Path = DEFAULT_ALPHAFOLD_ASSET_ROOT

    API_V1_PREFIX: str = "/api"
    CORS_ORIGINS: str | None = None
    TRUSTED_PROXY_CIDRS: str | None = None
    RATE_LIMIT_REQUESTS: int = Field(default=120, ge=1)
    RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60, ge=1)
    HEALTH_RATE_LIMIT_REQUESTS: int = Field(default=240, ge=1)

    HMAC_KEY_ID: str | None = None
    HMAC_KEY_SECRET: str | None = None
    HMAC_PREVIOUS_KEY_ID: str | None = None
    HMAC_PREVIOUS_KEY_SECRET: str | None = None
    HMAC_TIMESTAMP_SKEW_SECONDS: int = Field(default=300, ge=1)
    HMAC_NONCE_STORE_URL: str | None = None

    # Maximum authenticated request body size in bytes (C3 hardening).
    MAX_REQUEST_BODY_BYTES: int = Field(default=1_048_576, ge=1)

    # Pre-authentication rate limit keyed by direct peer IP (C1 hardening).
    # Applies only to /api requests that do NOT present a PHYTO-GW
    # Authorization header. Does not trust X-Forwarded-For or any
    # forwarded header before authentication.
    PRE_AUTH_RATE_LIMIT_REQUESTS: int = Field(default=500, ge=1)
    PRE_AUTH_RATE_LIMIT_WINDOW_SECONDS: int = Field(default=60, ge=1)

    @field_validator("DATABASE_URL", mode="before")
    def resolve_sqlite_path(cls, value: str) -> str:
        url = make_url(value)
        if (
            not url.drivername.startswith("sqlite")
            or not url.database
            or url.database == ":memory:"
            or url.database.startswith("file:")
        ):
            return value

        database_path = Path(url.database)
        if not database_path.is_absolute():
            database_path = PROJECT_ROOT / database_path
        return url.set(database=database_path.resolve().as_posix()).render_as_string(
            hide_password=False
        )

    @field_validator("ALPHAFOLD_ASSET_ROOT", mode="before")
    @classmethod
    def resolve_alphafold_asset_root(cls, value: str | Path) -> Path:
        if isinstance(value, str):
            value = value.strip()
            if not value:
                raise ValueError("ALPHAFOLD_ASSET_ROOT must not be empty")
            path = Path(value)
        elif isinstance(value, Path):
            path = value
        else:
            raise ValueError("ALPHAFOLD_ASSET_ROOT must be a filesystem path")

        if not path.is_absolute():
            path = PROJECT_ROOT / path
        return path.resolve()

    @field_validator("ENVIRONMENT", mode="before")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("ENVIRONMENT must be 'development' or 'production'")
        normalized = value.strip().lower()
        if normalized not in {"development", "production"}:
            raise ValueError("ENVIRONMENT must be 'development' or 'production'")
        return normalized

    @field_validator("API_V1_PREFIX")
    @classmethod
    def validate_api_prefix(cls, value: str) -> str:
        if not value.startswith("/") or value == "/" or value.endswith("/"):
            raise ValueError("API_V1_PREFIX must start with '/' and have no trailing slash")
        return value

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def normalize_cors_origins(cls, value: str | list[str] | None) -> str | None:
        if value is None:
            return None
        if isinstance(value, list):
            if not all(isinstance(origin, str) for origin in value):
                raise ValueError("CORS_ORIGINS must contain only origin strings")
            return ",".join(origin.strip() for origin in value)
        if not isinstance(value, str):
            raise ValueError("CORS_ORIGINS must be a comma-separated list or JSON array")

        value = value.strip()
        if value.startswith("["):
            try:
                origins = json.loads(value)
            except json.JSONDecodeError as error:
                raise ValueError("CORS_ORIGINS contains invalid JSON") from error
            if not isinstance(origins, list) or not all(
                isinstance(origin, str) for origin in origins
            ):
                raise ValueError("CORS_ORIGINS JSON value must be an array of strings")
            return ",".join(origin.strip() for origin in origins)
        return value

    @field_validator("TRUSTED_PROXY_CIDRS", mode="before")
    @classmethod
    def normalize_trusted_proxy_cidrs(
        cls, value: str | list[str] | None
    ) -> str | None:
        if value is None:
            return None
        if isinstance(value, list):
            if not all(isinstance(cidr, str) for cidr in value):
                raise ValueError("TRUSTED_PROXY_CIDRS must contain only CIDR strings")
            return ",".join(cidr.strip() for cidr in value)
        if not isinstance(value, str):
            raise ValueError("TRUSTED_PROXY_CIDRS must be a comma-separated list")
        return value.strip()

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )

    @property
    def allowed_cors_origins(self) -> list[str]:
        configured = (
            [origin.strip() for origin in self.CORS_ORIGINS.split(",") if origin.strip()]
            if self.CORS_ORIGINS is not None
            else []
        )
        if self.ENVIRONMENT == "development":
            configured = [*DEVELOPMENT_CORS_ORIGINS, *configured]
        return list(dict.fromkeys(configured))

    @property
    def trusted_proxy_networks(
        self,
    ) -> tuple[ipaddress.IPv4Network | ipaddress.IPv6Network, ...]:
        if not self.TRUSTED_PROXY_CIDRS:
            return ()
        try:
            return tuple(
                ipaddress.ip_network(cidr.strip(), strict=False)
                for cidr in self.TRUSTED_PROXY_CIDRS.split(",")
                if cidr.strip()
            )
        except ValueError as error:
            raise ValueError(
                "TRUSTED_PROXY_CIDRS must contain valid IP networks"
            ) from error

    @model_validator(mode="after")
    def validate_environment_configuration(self):
        if self.CORS_ORIGINS is None:
            if self.ENVIRONMENT == "production":
                raise ValueError(
                    "CORS_ORIGINS is required when ENVIRONMENT=production"
                )
        elif not self.allowed_cors_origins:
            raise ValueError("CORS_ORIGINS must contain at least one origin")

        for origin in self.allowed_cors_origins:
            self._validate_origin(origin)

        if self.TRUSTED_PROXY_CIDRS:
            _ = self.trusted_proxy_networks

        if self.ENVIRONMENT == "production":
            if self.DEBUG:
                raise ValueError("DEBUG must be false when ENVIRONMENT=production")
            if "DATABASE_URL" not in self.model_fields_set:
                raise ValueError(
                    "DATABASE_URL must be explicitly configured when ENVIRONMENT=production"
                )
            if not self.TRUSTED_PROXY_CIDRS:
                raise ValueError(
                    "TRUSTED_PROXY_CIDRS is required when ENVIRONMENT=production"
                )
            if not self.HMAC_KEY_ID or not self.HMAC_KEY_SECRET:
                raise ValueError(
                    "HMAC_KEY_ID and HMAC_KEY_SECRET are required when ENVIRONMENT=production"
                )
            if not self.HMAC_NONCE_STORE_URL:
                raise ValueError(
                    "HMAC_NONCE_STORE_URL is required when ENVIRONMENT=production"
                )
        return self

    @staticmethod
    def _validate_origin(origin: str) -> None:
        if origin == "*" or "*" in origin:
            raise ValueError("CORS_ORIGINS must not contain wildcard origins")

        parsed = urlsplit(origin)
        try:
            port = parsed.port
        except ValueError as error:
            raise ValueError("CORS_ORIGINS contains an invalid origin port") from error

        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.hostname
            or not parsed.netloc
            or parsed.username is not None
            or parsed.password is not None
            or parsed.path
            or parsed.query
            or parsed.fragment
            or origin != origin.strip()
        ):
            raise ValueError(
                "Each CORS origin must be an exact http(s) origin without a path, query, or credentials"
            )
        if port is not None and not 1 <= port <= 65535:
            raise ValueError("CORS_ORIGINS contains an invalid origin port")


settings = Settings()
