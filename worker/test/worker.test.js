import test from "node:test";
import assert from "node:assert/strict";
import { createHash, createHmac } from "node:crypto";

import {
  buildCanonicalRequest,
  createNonce,
  sha256Hex,
  signRequest,
  unixTimestamp,
} from "../src/canonical.js";
import { handleRequest } from "../src/index.js";

const KEY_ID = "worker-key";
const SECRET = "worker-secret";
const PREV_KEY_ID = "worker-prev-key";
const PREV_SECRET = "worker-prev-secret";
const IP = "203.0.113.10";
const ORIGIN = "https://api.example.com";

function parseAuth(header) {
  const value = header.slice("PHYTO-GW ".length);
  return Object.fromEntries(
    value.split(",").map((part) => {
      const index = part.indexOf("=");
      return [part.slice(0, index), part.slice(index + 1)];
    }),
  );
}

function bytes(body) {
  if (body === undefined || body === null) return new Uint8Array();
  if (typeof body === "string") return new TextEncoder().encode(body);
  if (body instanceof ArrayBuffer) return new Uint8Array(body);
  if (ArrayBuffer.isView(body)) {
    return new Uint8Array(body.buffer, body.byteOffset, body.byteLength);
  }
  return new TextEncoder().encode(String(body));
}

async function expectedSignature({
  method,
  path,
  query,
  visitorIp,
  timestamp,
  nonce,
  body,
  secret,
}) {
  const bodyHash = createHash("sha256").update(bytes(body)).digest("hex");
  const canonical = [method.toUpperCase(), path, query, visitorIp, timestamp, nonce, bodyHash].join("\n");
  return createHmac("sha256", secret).update(canonical, "utf8").digest("hex");
}

function createMockFetch(handler) {
  const calls = [];
  const impl = async (url, init) => {
    const call = { url: String(url), init };
    calls.push(call);
    return handler(call, calls.length - 1);
  };
  return { impl, calls };
}

function makeEnv(overrides = {}) {
  return {
    HMAC_KEY_ID: KEY_ID,
    HMAC_KEY_SECRET: SECRET,
    API_ORIGIN: ORIGIN,
    ...overrides,
  };
}

function bodyBuffer(init) {
  if (init.body === undefined || init.body === null) return new Uint8Array();
  return new Uint8Array(init.body);
}

test("canonical request has exact seven fields and order", () => {
  const canonical = buildCanonicalRequest({
    method: "post",
    path: "/api/plants",
    query: "tag=a&tag=B",
    visitorIp: IP,
    timestamp: "1700000000",
    nonce: "nonce-1",
    bodyHash: "abc",
  });
  assert.equal(
    canonical,
    "POST\n/api/plants\ntag=a&tag=B\n203.0.113.10\n1700000000\nnonce-1\nabc",
  );
  assert.equal(canonical.split("\n").length, 7);
  assert.ok(!canonical.endsWith("\n"));
});

test("body hash matches independent SHA-256", async () => {
  assert.equal(
    await sha256Hex("hello"),
    createHash("sha256").update("hello").digest("hex"),
  );
  assert.equal(
    await sha256Hex(new Uint8Array()),
    createHash("sha256").update("").digest("hex"),
  );
});

test("signRequest produces a header verifiable with independent HMAC", async () => {
  const body = '{"name":"CDF3"}';
  const timestamp = "1700000000";
  const nonce = "nonce-1";
  const header = await signRequest({
    method: "POST",
    path: "/api/plants",
    query: "x=1",
    visitorIp: IP,
    timestamp,
    nonce,
    body,
    keyId: KEY_ID,
    secret: SECRET,
  });
  const parsed = parseAuth(header);
  assert.equal(parsed["key-id"], KEY_ID);
  assert.equal(parsed.ts, timestamp);
  assert.equal(parsed.nonce, nonce);
  assert.equal(parsed.ip, IP);
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "POST",
      path: "/api/plants",
      query: "x=1",
      visitorIp: IP,
      timestamp,
      nonce,
      body,
      secret: SECRET,
    }),
  );
});

test("nonce is unique and timestamp is current", () => {
  const nonces = new Set();
  for (let index = 0; index < 100; index += 1) nonces.add(createNonce());
  assert.equal(nonces.size, 100);
  for (const nonce of nonces) {
    assert.match(
      nonce,
      /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/,
    );
  }
  const now = Math.floor(Date.now() / 1000);
  assert.ok(Math.abs(now - unixTimestamp()) <= 2);
});

test("handler accepts valid signed POST and preserves method path query body", async () => {
  const body = '{"name":"CDF3"}';
  const request = new Request("https://gateway.example.com/api/plants?tag=a&tag=B", {
    method: "POST",
    headers: { "content-type": "application/json", "cf-connecting-ip": IP },
    body,
  });
  const { impl, calls } = createMockFetch(
    () => new Response(JSON.stringify({ ok: true }), { status: 200 }),
  );
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  assert.equal(calls.length, 1);
  const target = new URL(calls[0].url);
  assert.equal(target.pathname, "/api/plants");
  assert.equal(target.search, "?tag=a&tag=B");
  assert.equal(calls[0].init.method, "POST");
  assert.equal(Buffer.from(bodyBuffer(calls[0].init)).toString(), body);
  const parsed = parseAuth(calls[0].init.headers.get("authorization"));
  assert.equal(parsed.ip, IP);
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "POST",
      path: "/api/plants",
      query: "tag=a&tag=B",
      visitorIp: IP,
      timestamp: parsed.ts,
      nonce: parsed.nonce,
      body,
      secret: SECRET,
    }),
  );
});

test("handler preserves raw query order duplicates and encoding for GET", async () => {
  const query = "tag=a&tag=B&page=2&q=caf%C3%A9";
  const request = new Request(`https://gateway.example.com/api/plants?${query}`, {
    headers: { "cf-connecting-ip": IP },
  });
  const { impl, calls } = createMockFetch(() => new Response("{}", { status: 200 }));
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  assert.equal(new URL(calls[0].url).search, `?${query}`);
  const parsed = parseAuth(calls[0].init.headers.get("authorization"));
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "GET",
      path: "/api/plants",
      query,
      visitorIp: IP,
      timestamp: parsed.ts,
      nonce: parsed.nonce,
      body: new Uint8Array(),
      secret: SECRET,
    }),
  );
});

test("handler fails closed with 503 and no upstream call when configuration is missing", async () => {
  const request = new Request("https://gateway.example.com/api/plants", {
    headers: { "cf-connecting-ip": IP },
  });
  for (const overrides of [
    { HMAC_KEY_SECRET: "" },
    { HMAC_KEY_ID: "" },
    { API_ORIGIN: "" },
  ]) {
    const { impl, calls } = createMockFetch(() => new Response("unused", { status: 200 }));
    const response = await handleRequest(request, makeEnv(overrides), impl);
    assert.equal(response.status, 503);
    assert.equal(calls.length, 0);
  }
});

test("handler fails closed with 503 and no upstream call without visitor IP", async () => {
  const request = new Request("https://gateway.example.com/api/plants", {});
  const { impl, calls } = createMockFetch(() => new Response("unused", { status: 200 }));
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 503);
  assert.equal(calls.length, 0);
});

test("handler rejects oversized body with 413 and no upstream call", async () => {
  const request = new Request("https://gateway.example.com/api/plants", {
    method: "POST",
    headers: { "cf-connecting-ip": IP },
    body: "0123456789",
  });
  const { impl, calls } = createMockFetch(() => new Response("unused", { status: 200 }));
  const response = await handleRequest(request, makeEnv({ MAX_BODY_BYTES: "9" }), impl);
  assert.equal(response.status, 413);
  assert.equal(calls.length, 0);
});

test("handler passes OPTIONS through without signing or authorization", async () => {
  const request = new Request("https://gateway.example.com/api/plants?x=1", {
    method: "OPTIONS",
    headers: {
      origin: "http://localhost:4173",
      "access-control-request-method": "GET",
      "cf-connecting-ip": IP,
    },
  });
  const { impl, calls } = createMockFetch(
    () =>
      new Response(null, {
        status: 204,
        headers: { "access-control-allow-origin": "http://localhost:4173" },
      }),
  );
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 204);
  assert.equal(calls.length, 1);
  assert.equal(new URL(calls[0].url).pathname, "/api/plants");
  assert.equal(new URL(calls[0].url).search, "?x=1");
  assert.equal(calls[0].init.method, "OPTIONS");
  assert.equal(calls[0].init.headers.get("authorization"), null);
});

test("handler returns 502 without leaking secrets when upstream fails", async () => {
  const request = new Request("https://gateway.example.com/api/plants", {
    method: "POST",
    headers: { "content-type": "application/json", "cf-connecting-ip": IP },
    body: '{"name":"CDF3"}',
  });
  const impl = async () => {
    throw new Error("upstream down");
  };
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 502);
  const text = await response.text();
  assert.ok(!text.includes(SECRET));
});

test("previous-key signing produces a verifiable header", async () => {
  const body = "";
  const header = await signRequest({
    method: "GET",
    path: "/api/plants",
    query: "",
    visitorIp: IP,
    timestamp: "1700000000",
    nonce: "nonce-prev",
    body,
    keyId: PREV_KEY_ID,
    secret: PREV_SECRET,
  });
  const parsed = parseAuth(header);
  assert.equal(parsed["key-id"], PREV_KEY_ID);
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "GET",
      path: "/api/plants",
      query: "",
      visitorIp: IP,
      timestamp: "1700000000",
      nonce: "nonce-prev",
      body,
      secret: PREV_SECRET,
    }),
  );
});

test("handler re-signs a one-hop 307 redirect for the new path", async () => {
  const body = '{"name":"CDF3"}';
  const request = new Request("https://gateway.example.com/api/plants/", {
    method: "POST",
    headers: { "content-type": "application/json", "cf-connecting-ip": IP },
    body,
  });
  const { impl, calls } = createMockFetch((_call, index) => {
    if (index === 0) {
      return new Response(null, { status: 307, headers: { location: "/api/plants" } });
    }
    return new Response(JSON.stringify({ ok: true }), { status: 200 });
  });
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  assert.equal(calls.length, 2);
  assert.equal(new URL(calls[0].url).pathname, "/api/plants/");
  assert.equal(new URL(calls[1].url).pathname, "/api/plants");
  const first = parseAuth(calls[0].init.headers.get("authorization"));
  const second = parseAuth(calls[1].init.headers.get("authorization"));
  assert.equal(
    first.sig,
    await expectedSignature({
      method: "POST",
      path: "/api/plants/",
      query: "",
      visitorIp: IP,
      timestamp: first.ts,
      nonce: first.nonce,
      body,
      secret: SECRET,
    }),
  );
  assert.equal(
    second.sig,
    await expectedSignature({
      method: "POST",
      path: "/api/plants",
      query: "",
      visitorIp: IP,
      timestamp: second.ts,
      nonce: second.nonce,
      body,
      secret: SECRET,
    }),
  );
});

test("handler replaces client authorization and strips hop-by-hop and CF headers", async () => {
  const request = new Request("https://gateway.example.com/api/plants", {
    headers: {
      "content-type": "application/json",
      origin: "http://localhost:4173",
      "cf-connecting-ip": IP,
      authorization: "client-secret",
    },
  });
  const { impl, calls } = createMockFetch(() => new Response("{}", { status: 200 }));
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  const headers = calls[0].init.headers;
  assert.equal(headers.get("authorization").startsWith("PHYTO-GW "), true);
  assert.notEqual(headers.get("authorization"), "client-secret");
  assert.equal(headers.has("cf-connecting-ip"), false);
  assert.equal(headers.has("host"), false);
  assert.equal(headers.has("content-length"), false);
  assert.equal(headers.get("content-type"), "application/json");
  assert.equal(headers.get("origin"), "http://localhost:4173");
});

test("handler preserves binary bodies byte for byte", async () => {
  const body = new Uint8Array([0, 1, 2, 255, 254]);
  const request = new Request("https://gateway.example.com/api/binary", {
    method: "POST",
    headers: { "content-type": "application/octet-stream", "cf-connecting-ip": IP },
    body,
  });
  const { impl, calls } = createMockFetch(() => new Response("{}", { status: 200 }));
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  assert.deepEqual(Buffer.from(bodyBuffer(calls[0].init)), Buffer.from(body));
  const parsed = parseAuth(calls[0].init.headers.get("authorization"));
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "POST",
      path: "/api/binary",
      query: "",
      visitorIp: IP,
      timestamp: parsed.ts,
      nonce: parsed.nonce,
      body,
      secret: SECRET,
    }),
  );
});

test("handler sends no body for GET and signs the empty-body hash", async () => {
  const request = new Request("https://gateway.example.com/api/plants?x=1", {
    headers: { "cf-connecting-ip": IP },
  });
  const { impl, calls } = createMockFetch(() => new Response("{}", { status: 200 }));
  const response = await handleRequest(request, makeEnv(), impl);
  assert.equal(response.status, 200);
  assert.equal(calls[0].init.method, "GET");
  assert.equal(calls[0].init.body, undefined);
  const parsed = parseAuth(calls[0].init.headers.get("authorization"));
  assert.equal(
    parsed.sig,
    await expectedSignature({
      method: "GET",
      path: "/api/plants",
      query: "x=1",
      visitorIp: IP,
      timestamp: parsed.ts,
      nonce: parsed.nonce,
      body: new Uint8Array(),
      secret: SECRET,
    }),
  );
});