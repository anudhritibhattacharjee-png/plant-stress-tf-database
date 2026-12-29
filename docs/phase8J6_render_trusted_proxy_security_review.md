# Phase 8J.6 - Render Trusted-Proxy Security Review

**Review date:** 2026-11-23

**Status:** Read-only investigation and planning. No application source, deployment package, database, or Git state was changed.

## 1. Executive summary

Classification: **BLOCKED - no sufficiently supported secure Render proxy configuration has been established**.

The application has a security-conscious implementation, but it also requires an operator-supplied `TRUSTED_PROXY_CIDRS` value in production. It determines client identity by first inspecting ASGI `scope["client"]`, and only reads `X-Forwarded-For` when the direct peer address belongs to a configured trusted network. That design is safe only when the configured networks accurately describe every proxy peer that may reach the application and when the forwarded-header chain is generated or overwritten by that trusted proxy.

The reviewed official Render documentation establishes the following:

- Render web services receive inbound traffic through a Render load balancer and bind to `0.0.0.0:$PORT`.
- Render does not document a stable, application-facing list of inbound proxy/load-balancer CIDRs for this trusted-proxy allowlist.
- The official outbound-IP documentation describes source ranges for traffic initiated by Render services, not inbound proxy peers.
- Render DDoS protection is automatic, but it is not a replacement for application client-IP verification or a replacement for a distributed rate limiter.
- Render inbound IP rules can restrict client source ranges at the platform edge, but they are available for web services only on Scale/Enterprise plans and do not themselves establish a documented client-IP header contract.
- Render paid persistent disks are single-instance only and prevent scaling, which makes the current in-memory limiter a deliberate single-instance design.

No verified official Render documentation established:

- A supported `TRUSTED_PROXY_CIDRS` value.
- An authoritative ingress peer CIDR list.
- Which client-IP header is guaranteed.
- Whether Render overwrites or appends to `X-Forwarded-For`.
- A documented trusted-chain parsing rule.

Therefore, guessed proxy ranges must not be used. The safe current recommendation is to keep production deployment blocked until Render confirms the ingress trust contract or until a separately approved architecture removes this dependency.

## 2. Current proxy implementation

### Configuration

The relevant implementation is in `backend/app/config.py`:

- `TRUSTED_PROXY_CIDRS` is read as a comma-separated string or list.
- Each value is parsed and converted to an IPv4 or IPv6 network using `ipaddress.ip_network(..., strict=False)`.
- Invalid networks raise a configuration error.
- In development, an omitted value is allowed.
- In production, validation rejects startup if `TRUSTED_PROXY_CIDRS` is empty.
- Production also requires `ENVIRONMENT=production`, `DEBUG=false`, explicit `DATABASE_URL`, and exact `CORS_ORIGINS`.

Production startup is fail-closed when the proxy list is missing or when proxy CIDRs are malformed. It does not silently remove proxy validation.

### Client-IP determination

`backend/app/rate_limit.py` determines a limiter identity as follows:

1. It reads the direct ASGI peer from `scope["client"]`.
2. If no trusted networks exist, or the direct peer is not in a trusted network, it uses the direct peer address.
3. Only if the direct peer is trusted does it read `X-Forwarded-For`.
4. It validates header length and the number of addresses.
5. It parses every forwarded address as an IP address.
6. It walks the forwarded chain backwards and selects the first address not inside a trusted network.
7. If the header is missing or malformed, it falls back to the direct peer.

This is more secure than using `X-Forwarded-For` unconditionally, but it is not safe unless the application receives exact proxy peer knowledge and an understood forwarded-header contract.

### Middleware and startup behavior

`backend/app/main.py` installs `RateLimitMiddleware` with:

- `api_prefix`
- API request limit
- Health request limit
- Fixed-window duration
- The validated trusted proxy network tuple

It also preserves exact-origin, credential-free CORS. This review does not identify a CORS change as an approved proxy solution.

## 3. Current authoritative Render documentation findings

### Web Services and inbound forwarding

Official reference: [Render Web Services](https://render.com/docs/web-services)

Accessed: 2026-11-23

Verified facts:

- A web service binds to `0.0.0.0` and the platform forwards inbound requests to the service port.
- Render exposes a load balancer in front of web services.
- The load balancer terminates TLS and forwards HTTPS traffic to the service over HTTP.
- The application is not directly reachable over the public internet.
- The service uses the platform-provided `PORT` value.

This confirms the architectural need for proxy trust, but it does not publish the load-balancer peer CIDRs or define the exact forwarded-header trust contract needed by the current implementation.

### FastAPI deployment instructions

Official reference: [Deploy a FastAPI app on Render](https://render.com/docs/deploy-fastapi)

Accessed: 2026-11-23

Verified fact:

- Render supports FastAPI and recommends binding Uvicorn to `0.0.0.0` and `$PORT`.

The example instructions do not provide trusted-proxy configuration or client-IP forwarding guidance.

### Outbound IP addresses

Official reference: [Outbound IP Addresses](https://render.com/docs/outbound-ip-addresses)

Accessed: 2026-11-23

Verified facts:

- These ranges describe traffic initiated by Render services.
- They are suitable for allowlisting an external system receiving outbound traffic.
- They are not evidence of the source addresses of Render's inbound load balancer.

These ranges must not be used for `TRUSTED_PROXY_CIDRS`.

### Inbound IP rules

Official reference: [Inbound IP Rules](https://render.com/docs/inbound-ip-rules)

Accessed: 2026-11-23

Verified facts:

- All workspaces can restrict managed Postgres and Key Value inbound clients.
- Scale and Enterprise workspaces can set inbound IP rules for web services, static sites, environments, and workspaces.
- Rules block disallowed sources with HTTP 403 before requests reach a web service.
- Rules support IPv4 CIDR ranges only.
- Rules apply to public-internet connections, not private network communication.
- Rules do not establish or define application-level trusted-header parsing.

This is a secure edge filtering mechanism only if the owner can permit or restrict by a known public source range. It does not prove the original browser IP is forwarded in a trustworthy header to the application.

### DDoS protection

Official reference: [DDoS Protection](https://render.com/docs/ddos-protection)

Accessed: 2026-11-23

Verified facts:

- Render provides platform DDoS protection for hosted applications.
- It is automatic and does not require application configuration.

This is useful at the edge, but it does not provide per-client application rate-limiting identity.

### Persistent disks and scaling

Official references:

- [Persistent Disks](https://render.com/docs/disks)
- [Scaling](https://render.com/docs/scaling)

Accessed: 2026-11-23

Verified facts:

- Persistent disks are attached to only one service instance.
- Disk-backed services cannot scale to multiple instances.
- Render load-balances incoming traffic across multiple instances for scaled services.

These facts align with the current single-instance SQLite design. They also mean an in-memory rate limiter remains process-local and cannot be shared across instances.

## 4. Header and IP trust analysis

### `X-Forwarded-For`

The application uses `X-Forwarded-For` rather than trusting any single header. This is only safe under a strict trust boundary:

1. Every direct peer not in `TRUSTED_PROXY_CIDRS` must be rejected or ignored for forwarded-IP purposes.
2. The trusted proxy must remove or overwrite client-supplied forwarding values.
3. The application must trust exactly the proxy's final appended chain format.
4. The configured network list must remain complete and updated.

No official public Render page reviewed on 2026-11-23 documents all four properties.

### Security risks

Do not trust arbitrary `X-Forwarded-For` values because a client could send a fabricated first address and bypass or manipulate per-client limits. A broad trusted-network value would make the application accept spoofed forwarding values from non-proxy sources that appear to originate inside that network.

Likewise, Render outbound-IP ranges must not be used as proxy ranges. They describe outgoing traffic and may be different from inbound load-balancer peers.

## 5. Rate-limiting implications

The implementation uses an in-process fixed-window limiter:

- API limit: 120 requests per 60 seconds by default.
- Health limit: 240 requests per 60 seconds by default.
- The state is bounded to 10,000 client/category keys.
- State resets on process restart or service spin down.
- State is not shared across service instances.
- Requests are grouped by category and client identity.

If the trusted proxy cannot provide verified client identity, the limiter may:

- Group unrelated users behind one direct peer address.
- Apply a shared aggregate limit unnecessarily.
- Fail to distinguish abusive users from ordinary users.

This does not make Render's platform DDoS protection a substitute for application rate limiting. The controls operate at different layers and protect against different failure modes.

The current deployment architecture also uses SQLite and is designed for one instance, so a distributed limiter would require a separate storage/control design and is not available in the current package.

## 6. Available secure configuration options

### A. Official Render ingress ranges

**Status:** NOT ESTABLISHED.

Security advantages:

- Could provide a precise direct-peer allowlist if Render officially published stable CIDRs.
- Would allow the application to parse a documented forwarding chain.

Security limitations:

- No verified public documentation identified such ranges.
- Render outbound IP ranges are not ingress ranges.
- Provider-owned ranges may change unless Render publishes an update contract.

Required change:

- Obtain the exact authoritative CIDRs and forwarded-header contract.
- Set `TRUSTED_PROXY_CIDRS` to only those verified networks.
- Add tests for trusted/untrusted peers and malformed headers.

Suitability:

- Safe only after written, provider-documentation-backed evidence.
- Not presently suitable for deployment.

### B. Documented trustworthy client-IP header

**Status:** NOT ESTABLISHED.

Security advantages:

- Could identify users without trusting the entire arbitrary header chain.
- Could permit per-client application rate limiting.

Security limitations:

- No reviewed Render documentation establishes this header.
- Trust is unsafe until the provider documents overwrite/append behavior and the direct peer boundary.

Required change:

- Add a provider-specific header setting and strict parsing only after evidence.
- Preserve or strengthen rejection of untrusted forwarding values.

Suitability:

- No evidence currently supports this option.

### C. Alternative rate limiting without forwarded headers

**Status:** POTENTIALLY SAFE, requires engineering approval.

Security advantages:

- Avoids arbitrary forwarded-header trust.
- Keeps direct-peer or provider-edge aggregation under explicit control.
- Can preserve a per-process or edge-based limit.

Security limitations:

- Direct peer aggregation may treat many users as one client.
- A provider edge control is not yet configured or documented as application-specific in this audit.
- An in-memory process-local limiter remains weak in scaled or restarted deployments.

Required change:

- Remove dependency on `X-Forwarded-For` or retain it only for a verified proxy contract.
- Prefer provider-edge controls, authenticated application identities, or a separately designed distributed limiter.
- Update tests and operations before changing `TRUSTED_PROXY_CIDRS` requirements.

Suitability:

- The safest short-term option is to keep proxy validation fail-closed and use platform DDoS protection.
- A provider edge limiter or an explicitly approved direct-peer limiter could be suitable for a later deployment if tested.

### D. Keep production blocked

**Status:** RECOMMENDED.

Security advantages:

- Preserves fail-closed startup.
- Avoids guessed CIDRs and spoofable header trust.
- Keeps CORS and rate-limit controls intact.

Security limitations:

- Prevents public deployment.
- Leaves the service without a completed Render proxy configuration.

Required change:

- None is required to preserve security.
- Resolve a secure proxy contract or approve an alternative architecture in a separate engineering phase.

Suitability:

- This is the correct recommendation until authoritative evidence is available.

## 7. Recommended approach

Use **Option D: keep production deployment blocked**.

The current implementation should not be weakened or deployed with guessed Render networks. Keep `TRUSTED_PROXY_CIDRS` mandatory and keep the direct-peer fallback behavior. Do not substitute Render outbound IP ranges.

The preferred future path, subject to owner approval and evidence, is:

1. Obtain written authoritative confirmation from Render for ingress peer ranges and forwarded-header behavior.
2. If such evidence exists, configure only the exact networks and add a dedicated proxy-validation test suite.
3. If Render cannot provide a verified client-IP contract, use provider-edge controls or a documented alternative host architecture instead of trusting `X-Forwarded-For`.
4. Keep the in-memory limiter for a single instance only unless it is replaced or supplemented with a distributed control.

No exact proxy CIDR value is recommended in this report.

## 8. Required engineering changes, if any

No change is required or authorized at this time. Changes would become necessary only after a secure option is approved.

Potential separate work could include:

- Removing or replacing `TRUSTED_PROXY_CIDRS` if a provider-controlled edge identity mechanism is selected.
- Adding an explicitly tested provider header and direct-peer trust boundary.
- Implementing provider-edge or distributed rate limiting.
- Updating production startup validation and deployment documentation.
- Adding tests for direct peer fallback, trusted proxies, malformed chains, and spoofed forwarding headers.

These are proposed engineering tasks, not current implementation recommendations.

## 9. Outstanding owner decisions

The owner must decide:

1. Whether to continue using Render after obtaining authoritative proxy evidence.
2. Whether to request written proxy/CIDR and header-contract confirmation from Render support.
3. Whether to approve an alternative provider or controlled reverse-proxy architecture.
4. Whether a provider-edge limit or direct-peer aggregate limit is acceptable for the project's traffic model.
5. Whether to retain the one-instance SQLite/in-memory limiter design or redesign rate limiting and storage.

No decision in this report authorizes a production change or service creation.

## 10. Final readiness classification

| Area | Classification |
|---|---|
| Trusted-proxy implementation review | VERIFIED |
| Render ingress CIDRs | BLOCKED |
| Render documented client-IP header | BLOCKED |
| Current application startup fail-closed behavior | VERIFIED |
| Arbitrary forwarded-header trust | BLOCKED / NOT APPROVED |
| Provider DDoS protection as edge protection | VERIFIED |
| In-memory single-instance rate limiter | VERIFIED / LIMITED |
| Secure Render production proxy configuration | BLOCKED |
| 72-file deployment package | VERIFIED UNCHANGED |
| Canonical database integrity | VERIFIED UNCHANGED |
| Biological source and prototype integrity | VERIFIED UNCHANGED |

Deployment remains blocked by the trusted-proxy issue. Public repository creation or hosting is not authorized by this review.

