import { useHealthStatus } from "../hooks/useHealthStatus.js";

export function HealthStatus() {
  const { result, retry, isChecking } = useHealthStatus();

  return (
    <div className={`health-card health-${result.state}`} aria-live="polite">
      <div className="health-indicator" aria-hidden="true">
        <span />
      </div>
      <div className="health-copy">
        <p className="health-title">{result.title}</p>
        <p className="health-message">{result.message}</p>
      </div>
      <button
        className="retry-button"
        type="button"
        onClick={retry}
        disabled={isChecking}
      >
        {isChecking ? "Checking…" : "Check again"}
      </button>
    </div>
  );
}
