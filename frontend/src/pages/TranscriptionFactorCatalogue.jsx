import { useCallback, useEffect, useMemo } from "react";
import { useLocation, useSearchParams } from "react-router-dom";
import {
  EmptyState,
  ErrorState,
  LoadingState,
} from "../components/RequestStates.jsx";
import { PageHeading } from "../components/PageHeading.jsx";
import { PaginationControls } from "../components/PaginationControls.jsx";
import { TranscriptionFactorCard } from "../components/TranscriptionFactorCard.jsx";
import { useApiResource } from "../hooks/useApiResource.js";
import { useDebouncedValue } from "../hooks/useDebouncedValue.js";
import {
  getAllItems,
  getFamilies,
  getPlants,
  getStressConditions,
  getTranscriptionFactors,
} from "../services/atlasApi.js";

const PAGE_SIZE = 20;

function getPlantValue(plant) {
  return plant.scientific_name || plant.common_name || plant.display_name;
}

function getPlantLabel(plant) {
  if (
    plant.common_name &&
    plant.scientific_name &&
    plant.common_name !== plant.scientific_name
  ) {
    return `${plant.common_name} — ${plant.scientific_name}`;
  }
  return plant.display_name || plant.common_name || plant.scientific_name;
}

function uniqueOptions(items, valueFor) {
  const options = new Map();
  for (const item of items) {
    const value = valueFor(item);
    if (value && !options.has(value)) {
      options.set(value, item);
    }
  }
  return [...options.values()];
}

export function TranscriptionFactorCatalogue() {
  const location = useLocation();
  const [searchParams, setSearchParams] = useSearchParams();
  const search = searchParams.get("search") || "";
  const plant = searchParams.get("plant") || "";
  const family = searchParams.get("family") || "";
  const stress = searchParams.get("stress") || "";
  const requestedPage = Number.parseInt(searchParams.get("page") || "1", 10);
  const page =
    Number.isInteger(requestedPage) && requestedPage > 0 ? requestedPage : 1;
  const debouncedSearch = useDebouncedValue(search.trim());

  const updateQuery = useCallback(
    (updates, resetPage = false) => {
      const next = new URLSearchParams(searchParams);
      for (const [key, value] of Object.entries(updates)) {
        if (value) {
          next.set(key, value);
        } else {
          next.delete(key);
        }
      }
      if (resetPage) {
        next.delete("page");
      }
      setSearchParams(next);
    },
    [searchParams, setSearchParams],
  );

  const loadFactors = useCallback(
    (signal) =>
      getTranscriptionFactors({
        page,
        pageSize: PAGE_SIZE,
        search: debouncedSearch,
        plant,
        family,
        stress,
        signal,
      }),
    [debouncedSearch, family, page, plant, stress],
  );
  const factors = useApiResource(loadFactors);

  const loadFilterOptions = useCallback(async (signal) => {
    const [plants, families, stresses] = await Promise.all([
      getAllItems(getPlants, signal),
      getAllItems(getFamilies, signal),
      getAllItems(getStressConditions, signal),
    ]);
    return { plants, families, stresses };
  }, []);
  const filterOptions = useApiResource(loadFilterOptions);

  const hasFilters = Boolean(search || plant || family || stress);
  const clearFilters = () => setSearchParams(new URLSearchParams());
  const updatePage = useCallback(
    (nextPage) => {
      const next = new URLSearchParams(searchParams);
      if (nextPage <= 1) {
        next.delete("page");
      } else {
        next.set("page", String(nextPage));
      }
      setSearchParams(next);
    },
    [searchParams, setSearchParams],
  );
  useEffect(() => {
    if (
      factors.status === "success" &&
      factors.data.total > 0 &&
      page > factors.data.total_pages
    ) {
      updatePage(factors.data.total_pages);
    }
  }, [
    factors.data?.total,
    factors.data?.total_pages,
    factors.status,
    page,
    updatePage,
  ]);
  const plantOptions = useMemo(
    () => uniqueOptions(filterOptions.data?.plants || [], getPlantValue),
    [filterOptions.data],
  );
  const familyOptions = useMemo(
    () =>
      uniqueOptions(
        filterOptions.data?.families || [],
        (option) => option.name,
      ),
    [filterOptions.data],
  );
  const stressOptions = useMemo(
    () =>
      uniqueOptions(
        filterOptions.data?.stresses || [],
        (option) => option.stress_name,
      ),
    [filterOptions.data],
  );

  return (
    <main className="page-shell catalogue-shell">
      <PageHeading
        eyebrow="Browse the atlas"
        title="Transcription factor catalogue"
        description="Search and filter the transcription factor records maintained by the PhytoStress API."
      />

      <section
        className="catalogue-controls"
        aria-label="Catalogue search and filters"
      >
        <label className="search-control">
          <span>Search TF records</span>
          <input
            type="search"
            value={search}
            onChange={(event) =>
              updateQuery({ search: event.target.value }, true)
            }
            placeholder="Search TF name or mechanism"
          />
        </label>
        <label>
          <span>Plant</span>
          <select
            className={plant ? "filter-selected" : undefined}
            value={plant}
            onChange={(event) => updateQuery({ plant: event.target.value }, true)}
            disabled={filterOptions.status !== "success"}
          >
            <option value="">All plants</option>
            {plantOptions.map((option) => (
              <option key={option.id} value={getPlantValue(option)}>
                {getPlantLabel(option)}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>TF family</span>
          <select
            className={family ? "filter-selected" : undefined}
            value={family}
            onChange={(event) => updateQuery({ family: event.target.value }, true)}
            disabled={filterOptions.status !== "success"}
          >
            <option value="">All families</option>
            {familyOptions.map((option) => (
              <option key={option.id} value={option.name}>
                {option.name}
              </option>
            ))}
          </select>
        </label>
        <label>
          <span>Stress condition</span>
          <select
            className={stress ? "filter-selected" : undefined}
            value={stress}
            onChange={(event) => updateQuery({ stress: event.target.value }, true)}
            disabled={filterOptions.status !== "success"}
          >
            <option value="">All stress conditions</option>
            {stressOptions.map((option) => (
              <option key={option.id} value={option.stress_name}>
                {option.stress_name}
              </option>
            ))}
          </select>
        </label>
        {hasFilters && (
          <button
            className="clear-filters"
            type="button"
            onClick={clearFilters}
          >
            Clear filters
          </button>
        )}
      </section>

      {filterOptions.status === "error" && (
        <ErrorState
          error={filterOptions.error}
          onRetry={filterOptions.retry}
          title="Filter choices unavailable"
        />
      )}
      {filterOptions.status === "loading" && (
        <p className="catalogue-guidance" role="status">
          Loading plant, family, and stress filter choices…
        </p>
      )}
      {filterOptions.status === "success" && (
        <p className="catalogue-guidance">
          Search matches TF names and mechanism/source text. Filters are applied
          by the API. Year filtering is not available on the TF list endpoint;
          identifier values are not included in its summary response.
        </p>
      )}

      <div className="catalogue-results-heading">
        <h2>Records</h2>
        {factors.status === "success" && (
          <span>{factors.data.total.toLocaleString()} matching records</span>
        )}
      </div>

      {factors.status === "loading" && (
        <LoadingState label="Loading transcription factors" />
      )}
      {factors.status === "error" && (
        <ErrorState
          error={factors.error}
          onRetry={factors.retry}
          title="Transcription factors unavailable"
        />
      )}
      {factors.status === "success" && factors.data.items.length === 0 && (
        <EmptyState title="No transcription factors found">
          Try a different search or clear one or more filters.
        </EmptyState>
      )}
      {factors.status === "success" && factors.data.items.length > 0 && (
        <>
          <div className="tf-grid">
            {factors.data.items.map((factor) => (
              <TranscriptionFactorCard
                key={factor.id}
                factor={factor}
                profileLocation={location}
              />
            ))}
          </div>
          {factors.data.total_pages > 1 && (
            <PaginationControls
              page={factors.data.page}
              totalPages={factors.data.total_pages}
              total={factors.data.total}
              onPageChange={updatePage}
            />
          )}
          <p className="catalogue-order-note">
            Records use the API’s stable order. Sorting across all matching
            pages is not currently supported.
          </p>
        </>
      )}
    </main>
  );
}
