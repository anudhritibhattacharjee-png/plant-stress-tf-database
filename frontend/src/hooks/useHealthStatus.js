import { useCallback, useEffect, useState } from "react";
import { ApiError, ApiNetworkError, getHealth } from "../services/apiClient.js";

const initialResult = {
  state: "checking",
  title: "Checking backend",
  message: "Contacting the API health endpoint…",
};

function classifyError(error) {
  if (
    error instanceof ApiNetworkError ||
    (error instanceof ApiError && error.status === 503)
  ) {
    return {
      state: "unavailable",
      title: "Backend unavailable",
      message: error.message,
    };
  }
  return {
    state: "error",
    title: "Request failed",
    message:
      error instanceof ApiError
        ? error.message
        : "The health check could not be completed. Try again.",
  };
}

export function useHealthStatus() {
  const [attempt, setAttempt] = useState(0);
  const [result, setResult] = useState(initialResult);

  const retry = useCallback(() => {
    setAttempt((value) => value + 1);
  }, []);

  useEffect(() => {
    const controller = new AbortController();
    setResult(initialResult);

    async function checkHealth() {
      try {
        const health = await getHealth({ signal: controller.signal });
        if (health?.status !== "ok" || health?.database !== "connected") {
          setResult({
            state: "unavailable",
            title: "Backend unavailable",
            message:
              "The API is responding, but its database is not connected.",
          });
          return;
        }
        setResult({
          state: "connected",
          title: "Backend connected",
          message: "The API and database health check succeeded.",
        });
      } catch (error) {
        if (!(error instanceof DOMException && error.name === "AbortError")) {
          setResult(classifyError(error));
        }
      }
    }

    checkHealth();
    return () => controller.abort();
  }, [attempt]);

  return {
    result,
    retry,
    isChecking: result.state === "checking",
  };
}
