import { Link } from "react-router-dom";

export function NotFoundPage() {
  return (
    <main className="page-shell compact-shell">
      <section className="next-section">
        <p className="eyebrow">Page not found</p>
        <h1>That page is not available</h1>
        <p>
          <Link to="/">Return to the dashboard</Link>
        </p>
      </section>
    </main>
  );
}
