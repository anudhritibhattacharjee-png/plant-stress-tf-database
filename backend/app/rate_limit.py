import ipaddress
import math
import time
from collections import OrderedDict
from typing import Iterable

from starlette.responses import JSONResponse


class InMemoryRateLimiter:
    def __init__(self, max_clients: int = 10_000):
        self._windows: OrderedDict[tuple[str, str], tuple[int, int]] = OrderedDict()
        self._max_clients = max_clients

    def allow(
        self, key: tuple[str, str], *, limit: int, window_seconds: int, now: float
    ) -> tuple[bool, int]:
        window_start = int(now // window_seconds)
        current = self._windows.get(key)
        if current is None or current[0] != window_start:
            count = 1
            allowed = True
        else:
            count = current[1] + 1
            allowed = count <= limit

        self._windows[key] = (window_start, count)
        self._windows.move_to_end(key)
        self._prune(window_start)

        retry_after = max(1, math.ceil((window_start + 1) * window_seconds - now))
        return allowed, retry_after

    def _prune(self, current_window: int) -> None:
        expired_before = current_window - 1
        while self._windows:
            oldest_key, (window, _) = next(iter(self._windows.items()))
            if window >= expired_before and len(self._windows) <= self._max_clients:
                break
            self._windows.pop(oldest_key)


def _is_trusted(
    address: ipaddress.IPv4Address | ipaddress.IPv6Address,
    networks: Iterable[ipaddress.IPv4Network | ipaddress.IPv6Network],
) -> bool:
    return any(
        address.version == network.version and address in network
        for network in networks
    )


def client_identifier(
    scope: dict,
    trusted_proxy_networks: Iterable[
        ipaddress.IPv4Network | ipaddress.IPv6Network
    ] = (),
) -> str:
    # Authenticated client (HMAC-verified visitor IP) takes precedence.
    authenticated = scope.get("authenticated_client")
    if authenticated:
        return str(authenticated)

    client = scope.get("client")
    peer = client[0] if client else "unknown"
    try:
        peer_address = ipaddress.ip_address(peer)
    except ValueError:
        return peer

    networks = tuple(trusted_proxy_networks)
    if not networks or not _is_trusted(peer_address, networks):
        return str(peer_address)

    headers = dict(scope.get("headers", ()))
    forwarded = headers.get(b"x-forwarded-for", b"")
    if not forwarded or len(forwarded) > 2048:
        return str(peer_address)

    try:
        forwarded_addresses = [
            ipaddress.ip_address(value.strip())
            for value in forwarded.decode("ascii").split(",")
        ]
    except (UnicodeDecodeError, ValueError):
        return str(peer_address)
    if not forwarded_addresses or len(forwarded_addresses) > 20:
        return str(peer_address)

    for address in reversed([*forwarded_addresses, peer_address]):
        if not _is_trusted(address, networks):
            return str(address)
    return str(forwarded_addresses[0])


class RateLimitMiddleware:
    def __init__(
        self,
        app,
        *,
        api_prefix: str,
        api_limit: int,
        health_limit: int,
        window_seconds: int,
        trusted_proxy_networks: Iterable[
            ipaddress.IPv4Network | ipaddress.IPv6Network
        ] = (),
    ):
        self.app = app
        self.api_prefix = api_prefix.rstrip("/")
        self.api_limit = api_limit
        self.health_limit = health_limit
        self.window_seconds = window_seconds
        self.trusted_proxy_networks = tuple(trusted_proxy_networks)
        self.limiter = InMemoryRateLimiter()

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        path = scope.get("path", "")
        method = scope.get("method", "")
        if (
            method == "OPTIONS"
            or not (
                path == self.api_prefix
                or path.startswith(f"{self.api_prefix}/")
            )
        ):
            await self.app(scope, receive, send)
            return

        health_path = f"{self.api_prefix}/health"
        is_health = path == health_path or path.startswith(f"{health_path}/")
        limit = self.health_limit if is_health else self.api_limit
        category = "health" if is_health else "api"
        client = client_identifier(scope, self.trusted_proxy_networks)
        allowed, retry_after = self.limiter.allow(
            (category, client),
            limit=limit,
            window_seconds=self.window_seconds,
            now=time.monotonic(),
        )
        if not allowed:
            response = JSONResponse(
                {"detail": "Rate limit exceeded. Retry later."},
                status_code=429,
                headers={"Retry-After": str(retry_after)},
            )
            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
