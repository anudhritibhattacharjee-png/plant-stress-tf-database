import { ApiError, requestJson, resolveApiAssetUrl } from "./apiClient.js";

const PAGE_SIZE_MAX = 100;

async function getPaginated(
  path,
  { page = 1, pageSize = 20, signal, ...filters } = {},
) {
  const params = new URLSearchParams({
    page: String(page),
    page_size: String(Math.min(pageSize, PAGE_SIZE_MAX)),
  });

  for (const [key, value] of Object.entries(filters)) {
    if (value !== undefined && value !== null && String(value).trim() !== "") {
      params.set(key, String(value).trim());
    }
  }

  const response = await requestJson(`${path}?${params.toString()}`, { signal });
  if (
    !response ||
    !Array.isArray(response.items) ||
    !Number.isInteger(response.total) ||
    response.total < 0 ||
    !Number.isInteger(response.page) ||
    !Number.isInteger(response.page_size) ||
    !Number.isInteger(response.total_pages)
  ) {
    throw new ApiError("The API returned an invalid paginated response.");
  }
  return response;
}

export function getTranscriptionFactors(options = {}) {
  return getPaginated("/transcription-factors", options);
}

export function getTranscriptionFactorProfile(tfId, { signal } = {}) {
  return requestJson(
    `/transcription-factors/${encodeURIComponent(tfId)}/full`,
    { signal },
  );
}

export async function searchAtlas(query, { limit = 20, signal } = {}) {
  const params = new URLSearchParams({
    q: query.trim(),
    limit: String(Math.min(Math.max(limit, 1), 100)),
  });
  const response = await requestJson(`/search?${params.toString()}`, { signal });
  const resultGroups = [
    "transcription_factors",
    "plants",
    "families",
    "stress_conditions",
    "target_genes",
    "pathways",
    "research_papers",
  ];

  if (
    !response ||
    typeof response.query !== "string" ||
    !Number.isInteger(response.total_matches) ||
    resultGroups.some((group) => !Array.isArray(response[group]))
  ) {
    throw new ApiError("The API returned an invalid global search response.");
  }
  return response;
}

export function getPlants(options = {}) {
  return getPaginated("/plants", options);
}

export function getFamilies(options = {}) {
  return getPaginated("/families", options);
}

export function getStressConditions(options = {}) {
  return getPaginated("/stress-conditions", options);
}

export function getPapers(options = {}) {
  return getPaginated("/papers", options);
}

export function getSequences(options = {}) {
  return getPaginated("/sequences", options);
}

export function getStructures(options = {}) {
  return getPaginated("/structures", options);
}

export function getInteractions(options = {}) {
  return getPaginated("/interactions", options);
}

export async function getAllItems(getPage, signal) {
  const firstPage = await getPage({ page: 1, pageSize: PAGE_SIZE_MAX, signal });
  if (firstPage.total_pages <= 1) {
    return firstPage.items;
  }

  const remainingPages = await Promise.all(
    Array.from({ length: firstPage.total_pages - 1 }, (_, index) =>
      getPage({ page: index + 2, pageSize: PAGE_SIZE_MAX, signal }),
    ),
  );
  return firstPage.items.concat(...remainingPages.map((response) => response.items));
}

async function getCompleteCollection(getPage, signal, errorMessage) {
  const firstPage = await getPage({ page: 1, pageSize: PAGE_SIZE_MAX, signal });
  const remainingPages =
    firstPage.total_pages > 1
      ? await Promise.all(
          Array.from({ length: firstPage.total_pages - 1 }, (_, index) =>
            getPage({ page: index + 2, pageSize: PAGE_SIZE_MAX, signal }),
          ),
        )
      : [];
  const uniqueItems = new Map();

  for (const item of [firstPage, ...remainingPages].flatMap(
    (response) => response.items,
  )) {
    uniqueItems.set(item.id, item);
  }

  if (uniqueItems.size !== firstPage.total) {
    throw new ApiError(errorMessage);
  }

  return [...uniqueItems.values()];
}

export function getAllPapers(signal) {
  return getCompleteCollection(
    getPapers,
    signal,
    "The API returned an incomplete or duplicated publication collection.",
  );
}

export function getPaperDoiHref(paper) {
  if (paper.doi_url?.startsWith("https://")) {
    return paper.doi_url;
  }
  if (paper.doi) {
    return `https://doi.org/${encodeURIComponent(paper.doi).replace(/%2F/gi, "/")}`;
  }
  return null;
}

export function isPendingStructure(structure) {
  return structure?.validation_status === "Pending Recomputation";
}

export function isComputedStructure(structure) {
  return (
    structure?.validation_status === "Computed" ||
    structure?.validation_status === "Verified"
  );
}

export function formatPtmValue(structure) {
  if (typeof structure?.ptm === "number" && Number.isFinite(structure.ptm)) {
    return structure.ptm.toFixed(2);
  }
  if (isPendingStructure(structure)) {
    return "Pending recomputation";
  }
  return "Not recorded";
}

const STRUCTURE_PLOT_SLOTS = [
  {
    kind: "pae",
    field: "pae_image_url",
    title: "Predicted Aligned Error (PAE)",
    description:
      "Expected residue-pair position error across ranked AlphaFold2 models.",
  },
  {
    kind: "plddt",
    field: "plddt_image_url",
    title: "Per-residue pLDDT confidence",
    description:
      "Local confidence score (0–100) along the amino acid sequence for ranks 1–5.",
  },
  {
    kind: "coverage",
    field: "coverage_image_url",
    title: "Multiple sequence alignment (MSA) coverage",
    description:
      "Homologous sequence depth and identity coverage used during structure prediction.",
  },
];

export function getStructurePlotGroups(structures = [], apiBaseUrl) {
  const groups = new Map();

  for (const structure of structures) {
    if (!structure || isPendingStructure(structure)) {
      continue;
    }

    const modelIdentifier = structure.model_identifier || `Structure ${structure.id}`;
    const groupKey = modelIdentifier;
    const existing = groups.get(groupKey);

    if (!existing) {
      groups.set(groupKey, {
        key: groupKey,
        modelIdentifier,
        plots: STRUCTURE_PLOT_SLOTS.map((slot) => ({
          key: `${groupKey}::${slot.kind}`,
          kind: slot.kind,
          title: slot.title,
          description: slot.description,
          url: resolveApiAssetUrl(structure[slot.field], apiBaseUrl),
        })),
      });
      continue;
    }

    for (const [index, slot] of STRUCTURE_PLOT_SLOTS.entries()) {
      if (!existing.plots[index].url) {
        existing.plots[index].url = resolveApiAssetUrl(
          structure[slot.field],
          apiBaseUrl,
        );
      }
    }
  }

  return [...groups.values()];
}

function getFamilyDistribution(transcriptionFactors) {
  const families = new Map();

  for (const factor of transcriptionFactors) {
    const familyId = factor.family_id;
    const key = familyId ?? factor.family_name ?? "unrecorded";
    const label =
      factor.family_name?.trim() ||
      (familyId === null || familyId === undefined
        ? "Family not recorded"
        : `Family ${familyId}`);
    const family = families.get(key) || { key: String(key), label, count: 0 };
    family.count += 1;
    families.set(key, family);
  }

  return [...families.values()].sort(
    (left, right) =>
      right.count - left.count || left.label.localeCompare(right.label),
  );
}

function getPublicationYearDistribution(papers) {
  const years = new Map();

  for (const paper of papers) {
    const year = Number.isInteger(paper.year) ? paper.year : null;
    years.set(year, (years.get(year) || 0) + 1);
  }

  return [...years.entries()]
    .map(([year, count]) => ({
      key: year === null ? "missing-year" : String(year),
      label: year === null ? "Year not recorded" : String(year),
      year,
      count,
    }))
    .sort(
      (left, right) =>
        (left.year ?? Number.POSITIVE_INFINITY) -
        (right.year ?? Number.POSITIVE_INFINITY),
    );
}

export async function getDashboardSummary(signal) {
  const [
    transcriptionFactors,
    papers,
    plants,
    families,
    stressConditions,
    sequences,
    structures,
    interactions,
  ] = await Promise.all([
    getCompleteCollection(
      getTranscriptionFactors,
      signal,
      "The API returned an incomplete or duplicated collection for dashboard analytics.",
    ),
    getCompleteCollection(
      getPapers,
      signal,
      "The API returned an incomplete or duplicated collection for dashboard analytics.",
    ),
    getPlants({ page: 1, pageSize: 1, signal }),
    getFamilies({ page: 1, pageSize: 1, signal }),
    getStressConditions({ page: 1, pageSize: 1, signal }),
    getSequences({ page: 1, pageSize: 1, signal }),
    getStructures({ page: 1, pageSize: 1, signal }),
    getInteractions({ page: 1, pageSize: 1, signal }),
  ]);
  const publicationYearDistribution = getPublicationYearDistribution(papers);

  return {
    metrics: [
      { label: "Transcription factors", total: transcriptionFactors.length },
      { label: "Plant species", total: plants.total },
      { label: "TF families", total: families.total },
      { label: "Stress conditions", total: stressConditions.total },
      { label: "Publications", total: papers.length },
      { label: "Protein sequences", total: sequences.total },
      { label: "AlphaFold structures", total: structures.total },
      { label: "Protein interactions", total: interactions.total },
    ],
    familyDistribution: getFamilyDistribution(transcriptionFactors),
    publicationYearDistribution,
  };
}
