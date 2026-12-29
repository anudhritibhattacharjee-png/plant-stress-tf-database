const ENCODER = new TextEncoder();

function toBytes(body) {
  if (body === null || body === undefined) return new Uint8Array();
  if (typeof body === "string") return ENCODER.encode(body);
  if (body instanceof ArrayBuffer) return new Uint8Array(body);
  if (ArrayBuffer.isView(body)) return body;
  return ENCODER.encode(String(body));
}

function toHex(bytes) {
  return Array.from(new Uint8Array(bytes), (byte) =>
    byte.toString(16).padStart(2, "0"),
  ).join("");
}

export async function sha256Hex(body) {
  const digest = await crypto.subtle.digest("SHA-256", toBytes(body));
  return toHex(digest);
}

export async function hmacSha256Hex(secret, message) {
  const key = await crypto.subtle.importKey(
    "raw",
    ENCODER.encode(secret),
    { name: "HMAC", hash: "SHA-256" },
    false,
    ["sign"],
  );
  const signature = await crypto.subtle.sign("HMAC", key, ENCODER.encode(message));
  return toHex(signature);
}

export function buildCanonicalRequest({
  method,
  path,
  query,
  visitorIp,
  timestamp,
  nonce,
  bodyHash,
}) {
  return [method.toUpperCase(), path, query, visitorIp, String(timestamp), nonce, bodyHash].join(
    "\n",
  );
}

export function createNonce() {
  if (typeof crypto.randomUUID === "function") return crypto.randomUUID();
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  const hex = toHex(bytes);
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export function unixTimestamp() {
  return Math.floor(Date.now() / 1000);
}

export async function signRequest({
  method,
  path,
  query,
  visitorIp,
  timestamp,
  nonce,
  body,
  keyId,
  secret,
}) {
  const bodyHash = await sha256Hex(body);
  const canonical = buildCanonicalRequest({
    method,
    path,
    query,
    visitorIp,
    timestamp,
    nonce,
    bodyHash,
  });
  const signature = await hmacSha256Hex(secret, canonical);
  return `PHYTO-GW key-id=${keyId},ts=${timestamp},nonce=${nonce},sig=${signature},ip=${visitorIp}`;
}