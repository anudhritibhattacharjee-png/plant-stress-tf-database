const configuredBaseUrl = import.meta.env?.VITE_API_BASE_URL?.trim();
const API_BASE_URL = (configuredBaseUrl || "/api").replace(/\/+$/, "");

export function resolveApiAssetUrl(assetPath, apiBaseUrl = API_BASE_URL) {
  if (typeof assetPath !== "string") {
    return null;
  }
  const trimmed = assetPath.trim();
  if (!trimmed) {
    return null;
  }

  if (/^[a-zA-Z][a-zA-Z0-9+.-]*:/.test(trimmed)) {
    try {
      const parsed = new URL(trimmed);
      if (parsed.protocol === "https:" || parsed.protocol === "http:") {
        return parsed.href;
      }
    } catch {
      return null;
    }
    return null;
  }

  if (!trimmed.startsWith("/") || trimmed.startsWith("//")) {
    return null;
  }

  const normalizedBase = (apiBaseUrl || "/api").replace(/\/+$/, "");
  if (normalizedBase === "/api") {
    return trimmed;
  }

  if (trimmed === "/api" || trimmed.startsWith("/api/")) {
    const suffix = trimmed.slice("/api".length);
    return `${normalizedBase}${suffix}`;
  }

  return `${normalizedBase}${trimmed}`;
}

export class ApiError extends Error {
  constructor(message, { status, detail } = {}) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.detail = detail;
  }
}

export class ApiNetworkError extends Error {
  constructor(message, options) {
    super(message, options);
    this.name = "ApiNetworkError";
  }
}

function getErrorMessage(payload, fallback) {
  if (typeof payload?.detail === "string") {
    return payload.detail;
  }
  if (Array.isArray(payload?.detail)) {
    return payload.detail
      .map((item) => item.msg)
      .filter(Boolean)
      .join("; ");
  }
  return fallback;
}

export async function requestJson(path, { signal, ...options } = {}) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  let response;

  try {
    response = await fetch(`${API_BASE_URL}${normalizedPath}`, {
      ...options,
      credentials: "omit",
      headers: {
        Accept: "application/json",
        ...options.headers,
      },
      signal,
    });
  } catch (error) {
    if (error.name === "AbortError") {
      throw error;
    }
    throw new ApiNetworkError(
      "The API could not be reached. Check the backend connection and try again.",
      { cause: error },
    );
  }

  const contentType = response.headers.get("content-type") || "";
  let payload = null;
  if (contentType.includes("application/json")) {
    try {
      payload = await response.json();
    } catch (error) {
      throw new ApiError("The API returned invalid JSON.", {
        status: response.status,
        detail: error.message,
      });
    }
  } else if (response.status !== 204) {
    const body = await response.text();
    if (body) {
      payload = { detail: body };
    }
  }

  if (!response.ok) {
    throw new ApiError(
      getErrorMessage(payload, `The API request failed (${response.status}).`),
      { status: response.status, detail: payload?.detail },
    );
  }

  return payload;
}

export function getHealth({ signal } = {}) {
  return requestJson("/health", { signal });
}

export { API_BASE_URL };
