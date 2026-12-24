export function LoadingState({ label = "Loading data" }) {
  return (
    <div className="request-state" role="status" aria-live="polite">
      <span className="loading-mark" aria-hidden="true" />
      <span>{label}…</span>
    </div>
  );
}

export function ErrorState({ error, onRetry, title = "Could not load data" }) {
  return (
    <div className="request-state request-error" role="alert">
      <div>
        <h2>{title}</h2>
        <p>{error?.message || "The API request failed. Please try again."}</p>
      </div>
      <button className="secondary-button" type="button" onClick={onRetry}>
        Retry
      </button>
    </div>
  );
}

export function EmptyState({ title, children }) {
  return (
    <div className="empty-state" role="status">
      <h2>{title}</h2>
      <p>{children}</p>
    </div>
  );
}
