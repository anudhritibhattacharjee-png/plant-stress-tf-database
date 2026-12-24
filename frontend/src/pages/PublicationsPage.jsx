import { useCallback, useEffect, useMemo, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import {
  EmptyState,
  ErrorState,
  LoadingState,
} from "../components/RequestStates.jsx";
import { PageHeading } from "../components/PageHeading.jsx";
import { useApiResource } from "../hooks/useApiResource.js";
import { getAllPapers, getPaperDoiHref } from "../services/atlasApi.js";

const CURRENT_YEAR = new Date().getFullYear();
const ALL_YEARS = "all";

function getYearBucket(year) {
  if (year === null || year === undefined || year === "") {
    return "missing";
  }
  if (!Number.isInteger(year) || year < 1000 || year > CURRENT_YEAR) {
    return "invalid";
  }
  return String(year);
}

function getYearLabel(paper) {
  const bucket = getYearBucket(paper.year);
  if (bucket === "missing") {
    return "Year not recorded";
  }
  if (bucket === "invalid") {
    return `Invalid year: ${String(paper.year)}`;
  }
  return bucket;
}

function getPubMedHref(pubmedId) {
  return pubmedId
    ? `https://pubmed.ncbi.nlm.nih.gov/${encodeURIComponent(pubmedId)}/`
    : null;
}

function PublicationCard({ paper }) {
  const doiHref = getPaperDoiHref(paper);
  const pubmedHref = getPubMedHref(paper.pubmed_id);

  return (
    <article
      className="publication-card"
      id={`paper-${paper.id}`}
      tabIndex={-1}
    >
      <div className="publication-card-heading">
        <span className="publication-year">{getYearLabel(paper)}</span>
        <span className="publication-record-id">Atlas record {paper.id}</span>
      </div>
      {doiHref ? (
        <a
          className="publication-title"
          href={doiHref}
          target="_blank"
          rel="noreferrer"
        >
          {paper.title || "Title unavailable"}
        </a>
      ) : (
        <h2 className="publication-title">{paper.title || "Title unavailable"}</h2>
      )}
      <div className="publication-metadata">
        {paper.authors && <p>{paper.authors}</p>}
        {paper.journal && <p>{paper.journal}</p>}
        {paper.doi && (
          <p>
            DOI:{" "}
            {doiHref ? (
              <a href={doiHref} target="_blank" rel="noreferrer">
                {paper.doi}
              </a>
            ) : (
              paper.doi
            )}
          </p>
        )}
        {pubmedHref && (
          <p>
            <a href={pubmedHref} target="_blank" rel="noreferrer">
              PubMed {paper.pubmed_id}
            </a>
          </p>
        )}
        {paper.raw_citation_text && (
          <details>
            <summary>Original citation</summary>
            <p>{paper.raw_citation_text}</p>
          </details>
        )}
      </div>
    </article>
  );
}

export function PublicationsPage() {
  const location = useLocation();
  const [selectedYear, setSelectedYear] = useState(ALL_YEARS);
  const loadPapers = useCallback((signal) => getAllPapers(signal), []);
  const resource = useApiResource(loadPapers);
  const papers = resource.data || [];

  const yearCounts = useMemo(() => {
    const counts = new Map();
    for (const paper of papers) {
      const bucket = getYearBucket(paper.year);
      counts.set(bucket, (counts.get(bucket) || 0) + 1);
    }
    return counts;
  }, [papers]);

  const validYears = useMemo(
    () =>
      [...yearCounts.keys()]
        .filter((year) => year !== "missing" && year !== "invalid")
        .sort((left, right) => Number(right) - Number(left)),
    [yearCounts],
  );

  const visiblePapers = useMemo(
    () =>
      papers
        .filter(
          (paper) =>
            selectedYear === ALL_YEARS ||
            getYearBucket(paper.year) === selectedYear,
        )
        .sort((left, right) => {
          const leftYear = getYearBucket(left.year);
          const rightYear = getYearBucket(right.year);
          const leftHasValidYear =
            leftYear !== "invalid" && leftYear !== "missing";
          const rightHasValidYear =
            rightYear !== "invalid" && rightYear !== "missing";

          if (leftHasValidYear !== rightHasValidYear) {
            return leftHasValidYear ? -1 : 1;
          }
          if (leftHasValidYear && leftYear !== rightYear) {
            return Number(rightYear) - Number(leftYear);
          }
          return left.id - right.id;
        }),
    [papers, selectedYear],
  );

  useEffect(() => {
    if (resource.status !== "success" || !location.hash) {
      return;
    }
    const paperId = location.hash.slice(1);
    document.getElementById(paperId)?.scrollIntoView({ block: "start" });
  }, [location.hash, resource.status, visiblePapers]);

  return (
    <main className="page-shell publications-shell">
      <PageHeading
        eyebrow="Research discovery"
        title="Research publications"
        description="Browse publication records from the PhytoStress API and filter the complete collection by publication year."
      >
        <Link className="secondary-button" to="/">
          Back to dashboard
        </Link>
      </PageHeading>

      {resource.status === "loading" && (
        <LoadingState label="Loading complete publication collection" />
      )}
      {resource.status === "error" && (
        <ErrorState
          error={resource.error}
          onRetry={resource.retry}
          title="Publications unavailable"
        />
      )}
      {resource.status === "success" && (
        <>
          <section
            className="publication-controls"
            aria-label="Publication filters"
          >
            <label className="publication-year-control">
              <span>Filter by publication year</span>
              <select
                value={selectedYear}
                onChange={(event) => setSelectedYear(event.target.value)}
              >
                <option value={ALL_YEARS}>
                  All years ({papers.length.toLocaleString()})
                </option>
                {validYears.map((year) => (
                  <option value={year} key={year}>
                    {year} ({yearCounts.get(year)})
                  </option>
                ))}
                {yearCounts.has("missing") && (
                  <option value="missing">
                    Year not recorded ({yearCounts.get("missing")})
                  </option>
                )}
                {yearCounts.has("invalid") && (
                  <option value="invalid">
                    Invalid year ({yearCounts.get("invalid")})
                  </option>
                )}
              </select>
            </label>
            {selectedYear !== ALL_YEARS && (
              <button
                className="secondary-button"
                type="button"
                onClick={() => setSelectedYear(ALL_YEARS)}
              >
                Clear year filter
              </button>
            )}
            <p className="publication-result-count" role="status" aria-live="polite">
              Showing {visiblePapers.length.toLocaleString()} of{" "}
              {papers.length.toLocaleString()} unique publications
            </p>
          </section>

          {papers.length === 0 ? (
            <EmptyState title="No publications available">
              The API returned no publication records.
            </EmptyState>
          ) : visiblePapers.length === 0 ? (
            <EmptyState title="No publications match this filter">
              Choose a different year or clear the year filter.
            </EmptyState>
          ) : (
            <>
              <div className="publication-list">
                {visiblePapers.map((paper) => (
                  <PublicationCard paper={paper} key={paper.id} />
                ))}
              </div>
              <p className="publication-data-note">
                Publication counts and year filters are derived from complete
                paginated API records, with each publication ID counted once.
                Metadata not supplied by the API is omitted.
              </p>
            </>
          )}
        </>
      )}
    </main>
  );
}
