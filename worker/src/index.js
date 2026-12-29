import { createNonce, signRequest, unixTimestamp } from "./canonical.js";

const DEFAULT_MAX_BODY_BYTES = 1048576;

function json(status, detail) {
  return new Response(JSON.stringify({ detail }), {
    status,
    headers: { "content-type": "application/json" },
  });
}

function splitRawUrl(rawUrl) {
  const url = new URL(rawUrl);
  const origin = url.origin;
  if (rawUrl.startsWith(origin)) {
    const rest = rawUrl.slice(origin.length);
    const queryIndex = rest.indexOf("?");
    return {
      path: queryIndex === -1 ? rest : rest.slice(0, queryIndex),
      query: queryIndex === -1 ? "" : rest.slice(queryIndex + 1),
    };
  }
  return {
    path: url.pathname,
    query: url.search.startsWith("?") ? url.search.slice(1) : url.search,
  };
}

function splitUrlParts(rawUrl) {
  const url = new URL(rawUrl);
  return {
    path: url.pathname,
    query: url.search.startsWith("?") ? url.search.slice(1) : url.search,
  };
}

function buildTarget(origin, path, query) {
  const base = new URL(origin);
  return new URL(`${base.origin}${path}${query ? `?${query}` : ""}`);
}

function forwardHeaders(headers) {
  const result = new Headers();
  for (const [key, value] of headers.entries()) {
    const lower = key.toLowerCase();
    if (
      lower === "authorization" ||
      lower === "host" ||
      lower === "content-length" ||
      lower === "connection" ||
      lower === "keep-alive" ||
      lower === "transfer-encoding" ||
      lower === "upgrade" ||
      lower.startsWith("cf-") ||
      lower.startsWith("cloudflare-")
    ) {
      continue;
    }
    result.set(key, value);
  }
  return result;
}

async function send({
  origin,
  path,
  query,
  method,
  body,
  headers,
  authorization,
  fetchImpl,
}) {
  const target = buildTarget(origin, path, query);
  const forward = forwardHeaders(headers);
  if (authorization) forward.set("authorization", authorization);
  return fetchImpl(target.toString(), {
    method,
    headers: forward,
    body: method === "GET" || method === "HEAD" ? undefined : body,
    redirect: "manual",
  });
}

async function signAndSend({
  clientIp,
  origin,
  path,
  query,
  method,
  body,
  headers,
  env,
  fetchImpl,
}) {
  const authorization = await signRequest({
    method,
    path,
    query,
    visitorIp: clientIp,
    timestamp: unixTimestamp(),
    nonce: createNonce(),
    body,
    keyId: env.HMAC_KEY_ID,
    secret: env.HMAC_KEY_SECRET,
  });
  return send({
    origin,
    path,
    query,
    method,
    body,
    headers,
    authorization,
    fetchImpl,
  });
}

export async function handleRequest(request, env, fetchImpl = fetch) {
  if (request.method === "OPTIONS") {
    if (!env.API_ORIGIN) return json(503, "Gateway misconfigured");
    const { path, query } = splitRawUrl(request.url);
    try {
      return await send({
        origin: env.API_ORIGIN,
        path,
        query,
        method: "OPTIONS",
        body: undefined,
        headers: request.headers,
        authorization: null,
        fetchImpl,
      });
    } catch {
      return json(502, "Upstream request failed");
    }
  }

  // Temporary diagnostic: boolean presence only, never values/lengths/hashes.
  console.log("diag: env present:", !!env);
  console.log("diag: HMAC_KEY_ID present:", !!env?.HMAC_KEY_ID);
  console.log("diag: HMAC_KEY_SECRET present:", !!env?.HMAC_KEY_SECRET);
  console.log("diag: API_ORIGIN present:", !!env?.API_ORIGIN);

  if (!env.HMAC_KEY_ID || !env.HMAC_KEY_SECRET || !env.API_ORIGIN) {
    return json(503, "Gateway misconfigured");
  }

  const clientIp = request.headers.get("cf-connecting-ip");
  if (!clientIp) return json(503, "Missing visitor IP");

  const maxBodyBytes = Number(env.MAX_BODY_BYTES) || DEFAULT_MAX_BODY_BYTES;
  const body = await request.arrayBuffer();
  if (body.byteLength > maxBodyBytes) {
    return json(413, "Request body too large");
  }

  const { path, query } = splitRawUrl(request.url);
  let response;
  try {
    response = await signAndSend({
      clientIp,
      origin: env.API_ORIGIN,
      path,
      query,
      method: request.method,
      body,
      headers: request.headers,
      env,
      fetchImpl,
    });
  } catch {
    return json(502, "Upstream request failed");
  }

  if (response.status === 307 || response.status === 308) {
    const location = response.headers.get("location");
    if (location) {
      const redirected = splitUrlParts(new URL(location, request.url).href);
      try {
        return await signAndSend({
          clientIp,
          origin: env.API_ORIGIN,
          path: redirected.path,
          query: redirected.query,
          method: request.method,
          body,
          headers: request.headers,
          env,
          fetchImpl,
        });
      } catch {
        return json(502, "Upstream request failed");
      }
    }
  }

  return response;
}

// Cloudflare Module Worker entry point.
// Delegates to handleRequest, preserving all security checks:
// HMAC signing, replay protection, fail-closed behavior, body limits,
// redirect re-signing, and header stripping.
export default {
  async fetch(request, env, ctx) {
    return handleRequest(request, env, fetch);
  },
};