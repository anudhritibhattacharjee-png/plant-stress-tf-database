const formatter = new Intl.NumberFormat();

export function MetricCard({ label, value }) {
  return (
    <article className="metric-card">
      <span className="metric-mark" aria-hidden="true" />
      <p>{label}</p>
      <strong>{formatter.format(value)}</strong>
      <span className="metric-source">API total</span>
    </article>
  );
}
