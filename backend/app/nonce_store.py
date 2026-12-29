"""
Nonce store abstraction for HMAC authentication replay protection.

Provides an abstract base class and implementations:

- NonceStore: abstract interface
- InMemoryNonceStore: thread-safe, single-process (development/test only)
- RedisNonceStore: shared, durable, multi-instance (production)

Production must configure HMAC_NONCE_STORE_URL and use RedisNonceStore.
Missing production nonce-store configuration fails closed.
"""

import abc
import threading
import time
from collections import OrderedDict


class NonceStore(abc.ABC):
    """Abstract nonce store for replay protection."""

    @abc.abstractmethod
    def record_nonce(self, nonce: str, ttl_seconds: int) -> bool:
        """
        Atomically record a nonce.

        Returns True if the nonce was accepted (first sighting),
        False if it was already recorded within the TTL window.
        """
        raise NotImplementedError

    @abc.abstractmethod
    def close(self) -> None:
        """Release store resources."""
        raise NotImplementedError


class InMemoryNonceStore(NonceStore):
    """
    Thread-safe in-memory nonce store.

    Intended for development and testing only. Not shared across
    processes or backend instances. Nonces expire after ttl_seconds.
    Never used as a fallback in production.
    """

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._nonces: "OrderedDict[str, float]" = OrderedDict()

    def record_nonce(self, nonce: str, ttl_seconds: int) -> bool:
        now = time.time()
        with self._lock:
            expired = [n for n, expiry in self._nonces.items() if now > expiry]
            for n in expired:
                del self._nonces[n]
            if nonce in self._nonces:
                return False
            self._nonces[nonce] = now + ttl_seconds
            return True

    def close(self) -> None:
        with self._lock:
            self._nonces.clear()


class RedisNonceStore(NonceStore):
    """
    Redis-backed shared nonce store for production.

    Requires the ``redis`` package and a configured HMAC_NONCE_STORE_URL.
    Uses SET NX EX for atomic create-if-absent with TTL.
    Store unavailability fails closed (raises).

    The ``redis`` package is imported lazily so that constructing the
    store does not require the package; it is only needed when
    ``record_nonce`` is called.
    """

    def __init__(self, url: str) -> None:
        self._url = url
        self._client = None

    def _get_client(self):
        if self._client is None:
            try:
                import redis  # type: ignore
            except ImportError as error:
                raise RuntimeError(
                    "redis package is required for RedisNonceStore"
                ) from error
            self._client = redis.Redis.from_url(
                self._url,
                socket_connect_timeout=5,
                socket_timeout=5,
                health_check_interval=30,
            )
        return self._client

    def record_nonce(self, nonce: str, ttl_seconds: int) -> bool:
        key = f"phystress:nonce:{nonce}"
        try:
            client = self._get_client()
            result = client.set(key, b"1", nx=True, ex=ttl_seconds)
            return result is True
        except Exception:
            # Store unavailable: fail closed
            raise

    def close(self) -> None:
        if self._client is not None:
            try:
                self._client.close()
            except Exception:
                pass


def create_nonce_store(url: str | None) -> NonceStore:
    """
    Factory: create a nonce store from a connection URL.

    Returns InMemoryNonceStore when url is None (development/test).
    Returns RedisNonceStore when url is configured (production).
    """
    if url is None:
        return InMemoryNonceStore()
    return RedisNonceStore(url)
