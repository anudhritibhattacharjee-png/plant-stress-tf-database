import { useCallback } from "react";
import { Link } from "react-router-dom";
import { HealthStatus } from "../components/HealthStatus.jsx";
import { MetricCard } from "../components/MetricCard.jsx";
import { PageHeading } from "../components/PageHeading.jsx";
import { ErrorState, LoadingState } from "../components/RequestStates.jsx";
import { useApiResource } from "../hooks/useApiResource.js";
import { getDashboardSummary } from "../services/atlasApi.js";

function DistributionChart({ title, description, items, unit }) {
  const maximum = Math.max(...items.map((item) => item.count), 0);

  return (
    <section className="distribution-card" aria-label={title}>
      <div className="distribution-heading">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
      {items.length === 0 ? (
        <p className="distribution-empty" role="status">
          No records are available for this distribution.
        </p>
      ) : (
        <ul className="distribution-list">
          {items.map((item) => (
            <li
              className="distribution-row"
              key={item.key}
              title={`${item.label}: ${item.count} ${unit}`}
            >
              <span className="distribution-label">{item.label}</span>
              <span className="distribution-track" aria-hidden="true">
                <span
                  className="distribution-bar"
                  style={{
                    width: `${maximum ? (item.count / maximum) * 100 : 0}%`,
                  }}
                />
              </span>
              <span className="distribution-count">{item.count}</span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

export function DashboardPage() {
  const loadSummary = useCallback(
    (signal) => getDashboardSummary(signal),
    [],
  );
  const summary = useApiResource(loadSummary);
  const transcriptionFactorCount =
    summary.data?.familyDistribution.reduce(
      (total, family) => total + family.count,
      0,
    ) || 0;
  const publicationCount =
    summary.data?.publicationYearDistribution.reduce(
      (total, year) => total + year.count,
      0,
    ) || 0;
  const publicationYearCount =
    summary.data?.publicationYearDistribution.filter(
      (year) => year.year !== null,
    ).length || 0;
  const publicationsWithoutYear =
    summary.data?.publicationYearDistribution.find(
      (year) => year.year === null,
    )?.count || 0;

  return (
    <main className="page-shell">
      <PageHeading
        eyebrow="Plant stress research database"
        title="PhytoStress TF Atlas"
        description="A research resource for exploring plant transcription factors and their reported relationships to stress responses."
      >
        <Link className="primary-button" to="/transcription-factors">
          Browse TF catalogue
        </Link>
      </PageHeading>

      <section className="connection-section dashboard-connection" aria-labelledby="connection-title">
        <div className="section-heading">
          <div>
            <p className="eyebrow">System status</p>
            <h2 id="connection-title">Backend connection</h2>
          </div>
          <span className="api-label">FastAPI</span>
        </div>
        <HealthStatus />
      </section>

      <section className="summary-section" aria-labelledby="summary-title">
        <div className="section-heading summary-heading">
          <div>
            <p className="eyebrow">Database overview</p>
            <h2 id="summary-title">Data at a glance</h2>
          </div>
          <span className="summary-note">Totals reported by the API</span>
        </div>

        {summary.status === "loading" && (
          <LoadingState label="Loading database totals" />
        )}
        {summary.status === "error" && (
          <ErrorState
            error={summary.error}
            onRetry={summary.retry}
            title="Dashboard data unavailable"
          />
        )}
        {summary.status === "success" && (
          <>
            <div className="metric-grid">
              {summary.data.metrics.map((metric) => (
                <MetricCard
                  key={metric.label}
                  label={metric.label}
                  value={metric.total}
                />
              ))}
            </div>
            <section
              className="dashboard-analytics"
              aria-labelledby="dashboard-analytics-title"
            >
              <div className="section-heading dashboard-analytics-heading">
                <div>
                  <p className="eyebrow">Research coverage</p>
                  <h2 id="dashboard-analytics-title">Database composition</h2>
                </div>
                <span className="summary-note">
                  Counts derived from complete API records
                </span>
              </div>
              <div className="dashboard-chart-grid">
                <DistributionChart
                  title="Transcription factors by family"
                  description={`${transcriptionFactorCount.toLocaleString()} TF records grouped by their single API-reported family.`}
                  items={summary.data.familyDistribution}
                  unit="TF records"
                />
                <DistributionChart
                  title="Publications by year"
                  description={`${publicationCount.toLocaleString()} unique paper records; ${publicationYearCount} years represented, ${publicationsWithoutYear} without a recorded year.`}
                  items={summary.data.publicationYearDistribution}
                  unit="paper records"
                />
              </div>
              <Link className="publication-browse-link" to="/publications">
                Browse publications by year
              </Link>
            </section>
            <p className="data-method">
              TF and publication distributions use complete paginated records,
              with each entity ID counted once. Other metric totals use their
              endpoints’ paginated <code>total</code> fields.
            </p>
          </>
        )}
      </section>

      <section className="dashboard-next" aria-labelledby="catalogue-prompt-title">
        <div>
          <p className="eyebrow">Start exploring</p>
          <h2 id="catalogue-prompt-title">Find a transcription factor</h2>
          <p>
            Search the catalogue and narrow results by plant, family, or
            associated stress condition.
          </p>
        </div>
        <Link className="secondary-button" to="/transcription-factors">
          Open catalogue
        </Link>
      </section>
    </main>
  );
}
