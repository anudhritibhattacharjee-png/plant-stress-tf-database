import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  EmptyState,
  ErrorState,
  LoadingState,
} from "../components/RequestStates.jsx";
import { PageHeading } from "../components/PageHeading.jsx";
import { useDebouncedValue } from "../hooks/useDebouncedValue.js";
import { getPaperDoiHref, searchAtlas } from "../services/atlasApi.js";

const RESULT_GROUPS = [
  { key: "transcription_factors", title: "Transcription factors" },
  { key: "plants", title: "Plants and species" },
  { key: "families", title: "TF families" },
  { key: "stress_conditions", title: "Stress conditions" },
  { key: "target_genes", title: "Target genes" },
  { key: "pathways", title: "Biological pathways" },
  { key: "research_papers", title: "Research publications" },
];

function getDescription(group, item) {
  switch (group) {
    case "transcription_factors":
      return [
        item.family_name,
        item.plant_name,
        item.regulatory_effect,
        item.stresses?.length ? `Stresses: ${item.stresses.join(", ")}` : null,
      ]
        .filter(Boolean)
        .join(" · ");
    case "plants":
      return [item.scientific_name, item.ncbi_taxonomy_id && `Taxonomy ${item.ncbi_taxonomy_id}`]
        .filter(Boolean)
        .join(" · ");
    case "families":
      return item.description;
    case "stress_conditions":
      return [item.stress_type, item.category].filter(Boolean).join(" · ");
    case "target_genes":
      return item.description;
    case "pathways":
      return item.pathway_type;
    case "research_papers":
      return [
        item.authors,
        item.journal,
        item.year,
      ]
        .filter(Boolean)
        .join(" · ");
    default:
      return "";
  }
}

function getTitle(group, item) {
  switch (group) {
    case "transcription_factors":
      return item.tf_name;
    case "plants":
      return item.display_name || item.common_name || item.scientific_name;
    case "families":
      return item.name;
    case "stress_conditions":
      return item.stress_name;
    case "target_genes":
      return item.gene_symbol;
    case "pathways":
      return item.pathway_name;
    case "research_papers":
      return item.title;
    default:
      return "Search result";
  }
}

function SearchResultItem({ group, item }) {
  const title = getTitle(group, item) || "Name unavailable";
  const description = getDescription(group, item);
  const paperLink = group === "research_papers" ? getPaperDoiHref(item) : null;
  const paperRecordPath = `/publications#paper-${item.id}`;

  return (
    <article className="global-search-result">
      {group === "transcription_factors" ? (
        <Link
          className="global-search-result-title"
          to={`/transcription-factors/${item.id}`}
        >
          {title}
        </Link>
      ) : paperLink ? (
        <a
          className="global-search-result-title"
          href={paperLink}
          target="_blank"
          rel="noreferrer"
        >
          {title}
        </a>
      ) : group === "research_papers" ? (
        <Link className="global-search-result-title" to={paperRecordPath}>
          {title}
        </Link>
      ) : (
        <h3 className="global-search-result-title">{title}</h3>
      )}
      {description && <p>{description}</p>}
      {group === "research_papers" && item.doi && (
        <p className="global-search-result-identifier">DOI: {item.doi}</p>
      )}
      {group === "transcription_factors" && (
        <p className="global-search-result-identifier">
          Atlas record {item.id}
          {item.identifiers_count > 0 &&
            ` · ${item.identifiers_count} linked identifier${item.identifiers_count === 1 ? "" : "s"}`}
        </p>
      )}
      {group !== "transcription_factors" && group !== "research_papers" && (
        <p className="global-search-result-identifier">Record {item.id}</p>
      )}
      {group === "research_papers" && (
        <p className="global-search-result-identifier">
          <Link to={paperRecordPath}>Open Atlas record {item.id}</Link>
        </p>
      )}
    </article>
  );
}

export function GlobalSearchPage() {
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebouncedValue(query.trim(), 300);
  const [retryCount, setRetryCount] = useState(0);
  const [resource, setResource] = useState({
    status: "idle",
    data: null,
    error: null,
  });
  const trimmedQuery = query.trim();
  const isDebouncing = Boolean(trimmedQuery) && trimmedQuery !== debouncedQuery;

  useEffect(() => {
    if (!debouncedQuery) {
      setResource({ status: "idle", data: null, error: null });
      return undefined;
    }

    const controller = new AbortController();
    setResource({ status: "loading", data: null, error: null });

    searchAtlas(debouncedQuery, { signal: controller.signal })
      .then((data) => {
        setResource({ status: "success", data, error: null });
      })
      .catch((error) => {
        if (error.name !== "AbortError") {
          setResource({ status: "error", data: null, error });
        }
      });

    return () => controller.abort();
  }, [debouncedQuery, retryCount]);

  const clearSearch = () => {
    setQuery("");
    setResource({ status: "idle", data: null, error: null });
  };
  const hasResults = resource.data?.total_matches > 0;

  return (
    <main className="page-shell global-search-shell">
      <PageHeading
        eyebrow="Explore the database"
        title="Global search"
        description="Search transcription factors, identifiers, species, stress conditions, targets, pathways, and publications."
      />

      <section className="global-search-panel" aria-label="Global database search">
        <label className="global-search-control">
          <span>Search all supported records</span>
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Try a TF name, accession, species, stress, gene, or DOI"
            aria-describedby="global-search-help"
          />
        </label>
        <button
          className="secondary-button"
          type="button"
          onClick={clearSearch}
          disabled={!query}
        >
          Clear search
        </button>
      </section>
      <p className="global-search-help" id="global-search-help">
        Results include up to 20 matches per category. Protein identifiers are
        matched through their linked transcription-factor records.
      </p>
      <Link className="global-search-publication-link" to="/publications">
        Browse publications by year
      </Link>

      {isDebouncing && <LoadingState label="Waiting to search" />}
      {!trimmedQuery && (
        <EmptyState title="Search the PhytoStress Atlas">
          Enter a term to find matching records across the supported database
          categories.
        </EmptyState>
      )}
      {!isDebouncing && resource.status === "loading" && (
        <LoadingState label="Searching the database" />
      )}
      {!isDebouncing && resource.status === "error" && (
        <ErrorState
          error={resource.error}
          onRetry={() => setRetryCount((count) => count + 1)}
          title="Search unavailable"
        />
      )}
      {!isDebouncing && resource.status === "success" && !hasResults && (
        <EmptyState title="No matching records">
          Try another name, identifier, or biological term.
        </EmptyState>
      )}
      {!isDebouncing && resource.status === "success" && hasResults && (
        <>
          <div className="global-search-summary" role="status" aria-live="polite">
            {resource.data.total_matches.toLocaleString()} results returned for
            “{resource.data.query}”
          </div>
          <div className="global-search-groups">
            {RESULT_GROUPS.map(({ key, title }) => {
              const items = resource.data[key];
              if (!items.length) {
                return null;
              }
              return (
                <section
                  className="global-search-group"
                  key={key}
                  aria-labelledby={`search-${key}-heading`}
                >
                  <div className="global-search-group-heading">
                    <h2 id={`search-${key}-heading`}>{title}</h2>
                    <span>{items.length}</span>
                  </div>
                  <div className="global-search-result-list">
                    {items.map((item) => (
                      <SearchResultItem
                        group={key}
                        item={item}
                        key={`${key}-${item.id}`}
                      />
                    ))}
                  </div>
                </section>
              );
            })}
          </div>
        </>
      )}
    </main>
  );
}
