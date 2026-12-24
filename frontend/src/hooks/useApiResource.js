import { useEffect, useState } from "react";

export function useApiResource(loader) {
  const [attempt, setAttempt] = useState(0);
  const [resource, setResource] = useState({
    status: "loading",
    data: null,
    error: null,
  });

  useEffect(() => {
    const controller = new AbortController();
    let active = true;

    setResource((current) => ({
      status: "loading",
      data: current.data,
      error: null,
    }));

    loader(controller.signal)
      .then((data) => {
        if (active) {
          setResource({ status: "success", data, error: null });
        }
      })
      .catch((error) => {
        if (active && error.name !== "AbortError") {
          setResource({ status: "error", data: null, error });
        }
      });

    return () => {
      active = false;
      controller.abort();
    };
  }, [attempt, loader]);

  return {
    ...resource,
    isLoading: resource.status === "loading",
    retry: () => setAttempt((value) => value + 1),
  };
}
