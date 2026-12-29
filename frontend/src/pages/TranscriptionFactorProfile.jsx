import { useCallback, useMemo, useState } from "react";
import { Link, useLocation, useParams } from "react-router-dom";
import { ErrorState, LoadingState } from "../components/RequestStates.jsx";
import { PageHeading } from "../components/PageHeading.jsx";
import { ProfileSection } from "../components/ProfileSection.jsx";
import { StringNetworkSection } from "../components/StringNetworkSection.jsx";
import { useApiResource } from "../hooks/useApiResource.js";
import { cytoscapeNetworksByTfId } from "../data/cytoscapeNetworks.js";
import { shouldShowStringNetwork } from "../data/stringNetwork.js";
import { resolveApiAssetUrl } from "../services/apiClient.js";
import {
  formatPtmValue,
  getStructurePlotGroups,
  getTranscriptionFactorProfile,
  isComputedStructure,
  isPendingStructure,
} from "../services/atlasApi.js";

function displayValue(value) {
  return value === null || value === undefined || value === ""
    ? "Not recorded"
    : value;
}

function SafeReferenceLink({ href, children }) {
  if (!href) {
    return children;
  }
  try {
    const url = new URL(href);
    if (url.protocol === "https:" || url.protocol === "http:") {
      return (
        <a href={url.href} target="_blank" rel="noreferrer">
          {children}
        </a>
      );
    }
  } catch {
    return children;
  }
  return children;
}

function Field({ label, children }) {
  return (
    <div className="profile-field">
      <dt>{label}</dt>
      <dd>{children}</dd>
    </div>
  );
}

function BasicInformation({ profile }) {
  return (
    <ProfileSection id="basic-information" title="Basic information">
      <dl className="profile-facts">
        <Field label="Database ID">{profile.id}</Field>
        <Field label="Plant / species">
          {profile.plant
            ? [
                profile.plant.common_name,
                profile.plant.scientific_name,
              ]
                .filter(Boolean)
                .filter((name, index, names) => names.indexOf(name) === index)
                .join(" — ") || displayValue(profile.plant.display_name)
            : "Not recorded"}
        </Field>
        <Field label="Taxonomy ID">
          {displayValue(profile.plant?.ncbi_taxonomy_id)}
        </Field>
        <Field label="TF family">
          {displayValue(profile.family?.name)}
        </Field>
        <Field label="Regulatory effect">
          {displayValue(profile.regulatory_effect)}
        </Field>
        <Field label="Dataset verification">
          {profile.is_verified ? "Marked verified in dataset" : "Not marked verified"}
        </Field>
        <Field label="Functional / mechanism annotation">
          {displayValue(profile.mechanism_description)}
        </Field>
        <Field label="Validation system">
          {displayValue(profile.validation_system)}
        </Field>
        <Field label="Evidence summary">
          {displayValue(profile.evidence_summary)}
        </Field>
        <Field label="TF family description">
          {displayValue(profile.family?.description)}
        </Field>
        <Field label="Source dataset">
          {displayValue(profile.source_dataset)}
        </Field>
      </dl>
      <p className="profile-caveat">
        Dataset verification and the evidence summary are reported as supplied
        by the API; they do not establish that every linked biological
        association was experimentally confirmed.
      </p>
    </ProfileSection>
  );
}

function StressInformation({ stresses }) {
  return (
    <ProfileSection
      id="stress-responses"
      title="Stress response"
      description="Stress conditions linked to this TF in the database."
      count={stresses.length}
      emptyMessage="No stress conditions are linked to this transcription factor."
    >
      <div className="profile-record-grid">
        {stresses.map((stress) => (
          <article className="profile-record-card" key={stress.id}>
            <h3>{displayValue(stress.stress_name)}</h3>
            <dl className="profile-facts compact-facts">
              <Field label="Stress type">{displayValue(stress.stress_type)}</Field>
              <Field label="Category">{displayValue(stress.category)}</Field>
            </dl>
          </article>
        ))}
      </div>
      {stresses.length > 0 && (
        <p className="profile-caveat">
          The current profile response does not include per-stress association
          evidence or regulatory-role details.
        </p>
      )}
    </ProfileSection>
  );
}

function PublicationInformation({ papers }) {
  return (
    <ProfileSection
      id="publications"
      title="Publications and references"
      count={papers.length}
      emptyMessage="No publications are linked to this transcription factor."
    >
      <div className="profile-record-grid">
        {papers.map((paper) => (
          <article className="profile-record-card" key={paper.id}>
            <h3>{displayValue(paper.title)}</h3>
            <dl className="profile-facts compact-facts">
              <Field label="Journal">{displayValue(paper.journal)}</Field>
              <Field label="Year">{displayValue(paper.year)}</Field>
              <Field label="Authors">{displayValue(paper.authors)}</Field>
              <Field label="DOI">
                {paper.doi ? (
                  <SafeReferenceLink href={paper.doi_url}>
                    {paper.doi}
                  </SafeReferenceLink>
                ) : (
                  "Not recorded"
                )}
              </Field>
              <Field label="PubMed ID">
                {displayValue(paper.pubmed_id)}
              </Field>
            </dl>
            {paper.raw_citation_text && (
              <p className="profile-citation">{paper.raw_citation_text}</p>
            )}
          </article>
        ))}
      </div>
      {papers.length > 0 && (
        <p className="profile-caveat">
          Paper-to-TF evidence notes are not included in the current profile
          response.
        </p>
      )}
    </ProfileSection>
  );
}

function IdentifierInformation({ identifiers }) {
  return (
    <ProfileSection
      id="identifiers"
      title="Gene and protein identifiers"
      count={identifiers.length}
      emptyMessage="No external identifiers are recorded for this transcription factor."
    >
      <div className="profile-table-wrap">
        <table className="profile-table">
          <thead>
            <tr>
              <th scope="col">Type</th>
              <th scope="col">Identifier</th>
              <th scope="col">Status</th>
              <th scope="col">Role</th>
            </tr>
          </thead>
          <tbody>
            {identifiers.map((identifier) => (
              <tr key={identifier.id}>
                <td>{displayValue(identifier.identifier_type)}</td>
                <td className="identifier-value">
                  {displayValue(identifier.identifier_value)}
                </td>
                <td>{displayValue(identifier.verification_status)}</td>
                <td>{identifier.is_primary ? "Primary" : "Additional"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </ProfileSection>
  );
}

function SequenceInformation({ sequences, cdf3SequenceId, tfName }) {
  const [copyStatus, setCopyStatus] = useState("");

  const copySequence = async (sequence) => {
    try {
      if (!navigator.clipboard?.writeText) {
        throw new Error("Clipboard access is unavailable in this browser.");
      }
      await navigator.clipboard.writeText(sequence);
      setCopyStatus("Sequence copied.");
    } catch (error) {
      setCopyStatus(error.message || "Could not copy the sequence.");
    }
  };

  const downloadSequence = (sequence) => {
    const aminoAcids = String(sequence.sequence ?? "").replace(/\s/g, "");
    if (!aminoAcids || !/^[A-Za-z*.-]+$/.test(aminoAcids)) {
      setCopyStatus("Could not download FASTA: the sequence contains invalid characters.");
      return;
    }

    const suppliedHeader = sequence.fasta_header
      ?.trim()
      .replace(/^>+\s*/, "")
      .replace(/\s+/g, " ");
    const header =
      suppliedHeader ||
      sequence.accession ||
      `${tfName || "Transcription factor"} protein sequence`;
    const wrappedSequence = aminoAcids.match(/.{1,60}/g).join("\n");
    const filenameSource = sequence.accession || tfName || "protein-sequence";
    const filename =
      filenameSource
        .replace(/[<>:"/\\|?*\u0000-\u001f]/g, "_")
        .replace(/\s+/g, "_")
        .replace(/[. ]+$/g, "") || "protein-sequence";
    const fasta = `>${header}\n${wrappedSequence}\n`;
    const downloadUrl = URL.createObjectURL(
      new Blob([fasta], { type: "text/x-fasta;charset=utf-8" }),
    );
    const downloadLink = document.createElement("a");
    downloadLink.href = downloadUrl;
    downloadLink.download = `${filename}.fasta`;
    downloadLink.click();
    window.setTimeout(() => URL.revokeObjectURL(downloadUrl), 0);
    setCopyStatus("FASTA download started.");
  };

  return (
    <ProfileSection
      id="protein-sequence"
      title="Protein sequence"
      count={sequences.length}
      emptyMessage="No protein sequence is available for this transcription factor."
    >
      <div className="profile-record-grid">
        {sequences.map((sequence) => (
          <article className="profile-record-card sequence-card" key={sequence.id}>
            <div className="sequence-heading">
              <div>
                <h3>{displayValue(sequence.accession)}</h3>
                <p>{displayValue(sequence.fasta_header)}</p>
              </div>
              <div className="sequence-actions">
                <button
                  className="secondary-button"
                  type="button"
                  onClick={() => copySequence(sequence.sequence)}
                >
                  Copy sequence
                </button>
                <button
                  className="secondary-button"
                  type="button"
                  onClick={() => downloadSequence(sequence)}
                >
                  Download FASTA
                </button>
              </div>
            </div>
            <pre className="sequence-text">{sequence.sequence}</pre>
            <dl className="profile-facts compact-facts">
              {cdf3SequenceId !== undefined &&
                sequence.id === cdf3SequenceId && (
                  <Field label="UniProt accession">{sequence.accession}</Field>
                )}
              <Field label="Length">
                {cdf3SequenceId !== undefined && sequence.id === cdf3SequenceId
                  ? `${sequence.sequence_length} aa`
                  : sequence.sequence_length}
              </Field>
              <Field label="Molecular weight">
                {displayValue(sequence.molecular_weight)}
              </Field>
              <Field label="Source file">
                {displayValue(sequence.source_filename)}
              </Field>
              <Field label="Validation">
                {displayValue(sequence.validation_status)}
              </Field>
              <Field label="Provenance">
                {displayValue(sequence.provenance)}
              </Field>
            </dl>
          </article>
        ))}
      </div>
      <p className="copy-status" role="status" aria-live="polite">
        {copyStatus}
      </p>
    </ProfileSection>
  );
}

function StructureInformation({ structures, hasCorrectedCdf3Sequence }) {
  const [unavailablePlotKeys, setUnavailablePlotKeys] = useState([]);
  const cdf3HistoricalRecords = structures.filter(
    (structure) =>
      structure.validation_status === "Pending Recomputation" &&
      structure.notes?.includes("Q9LZP7"),
  );
  const showCdf3Warning =
    hasCorrectedCdf3Sequence &&
    structures.length === 5 &&
    cdf3HistoricalRecords.length === 5;
  const plotGroups = useMemo(
    () => getStructurePlotGroups(structures),
    [structures],
  );

  return (
    <ProfileSection
      id="alphafold-structures"
      title="AlphaFold structure"
      description="AlphaFold2-pTM structure metadata, confidence metrics, PDB coordinate downloads, and diagnostic plots served via allowlisted API endpoints."
      count={structures.length}
      emptyMessage="No AlphaFold structure is recorded for this transcription factor."
    >
      {showCdf3Warning && (
        <>
          <p className="profile-caveat cdf3-structure-warning" role="note">
            <strong>Structure availability:</strong> No accepted structure
            corresponding to UniProt Q8LFV3 is registered. The five retained
            historical records all remain Pending Recomputation; their notes
            identify that they were generated using the mismatched Q9LZP7
            sequence.
          </p>
          <p className="profile-caveat">
            No Q8LFV3 ColabFold prediction files or structure records are
            registered.
          </p>
        </>
      )}
      <div className="profile-record-grid">
        {structures.map((structure) => {
          const pending = isPendingStructure(structure);
          const computed = isComputedStructure(structure);
          const pdbHref = !pending
            ? resolveApiAssetUrl(structure.pdb_url)
            : null;

          return (
            <article className="profile-record-card" key={structure.id}>
              <div className="structure-card-header">
                <h3>{displayValue(structure.model_identifier)}</h3>
                {structure.validation_status && (
                  <span
                    className={`structure-status-badge ${
                      computed
                        ? "structure-status-verified"
                        : "structure-status-pending"
                    }`}
                  >
                    {displayValue(structure.validation_status)}
                  </span>
                )}
              </div>
              <dl className="profile-facts compact-facts">
                <Field label="Structure ID">{structure.id}</Field>
                <Field label="Model identifier">
                  {displayValue(structure.model_identifier)}
                </Field>
                <Field label="Structure type">
                  {displayValue(structure.structure_type)}
                </Field>
                <Field label="Model rank">{structure.rank_num}</Field>
                <Field label="Mean pLDDT">
                  {displayValue(structure.mean_plddt)}
                </Field>
                <Field label="pTM">{formatPtmValue(structure)}</Field>
                <Field label="Template / homolog">
                  {displayValue(structure.template_homolog)}
                </Field>
                <Field label="Validation">
                  {displayValue(structure.validation_status)}
                </Field>
                <Field label="Notes">{displayValue(structure.notes)}</Field>
              </dl>
              {pending ? (
                <p className="structure-asset-note">
                  Coordinate download and diagnostic plots are withheld while
                  this historical record remains Pending Recomputation.
                </p>
              ) : pdbHref ? (
                <div className="structure-actions">
                  <a
                    className="secondary-button structure-download-link"
                    href={pdbHref}
                    download
                  >
                    Download PDB (Rank {structure.rank_num})
                  </a>
                </div>
              ) : (
                <p className="structure-asset-note">
                  PDB coordinate file is unavailable for this structure record.
                </p>
              )}
            </article>
          );
        })}
      </div>
      {plotGroups.length > 0 && (
        <div className="structure-plots-section">
          {plotGroups.map((group) => (
            <div className="structure-plot-suite" key={group.key}>
              <div className="structure-plots-heading">
                <h3>AlphaFold diagnostic visualisations — {group.modelIdentifier}</h3>
                <p>
                  Suite-level PAE, per-residue pLDDT, and MSA coverage plots
                  served from the backend structure asset API.
                </p>
              </div>
              <div className="structure-plots-grid">
                {group.plots.map((plot) => {
                  const isUnavailable =
                    !plot.url || unavailablePlotKeys.includes(plot.key);
                  const figureClassName =
                    plot.kind === "pae"
                      ? "structure-plot-figure structure-plot-wide"
                      : "structure-plot-figure";

                  if (isUnavailable) {
                    return (
                      <div
                        className={`${figureClassName} structure-plot-unavailable`}
                        key={plot.key}
                      >
                        <strong>{plot.title}</strong>
                        <span>
                          {plot.title} is unavailable for {group.modelIdentifier}.
                        </span>
                      </div>
                    );
                  }

                  return (
                    <figure className={figureClassName} key={plot.key}>
                      <a
                        className="structure-plot-link"
                        href={plot.url}
                        target="_blank"
                        rel="noreferrer"
                        aria-label={`Open full-size ${plot.title} for ${group.modelIdentifier}`}
                      >
                        <img
                          src={plot.url}
                          alt={`${plot.title} for ${group.modelIdentifier}`}
                          loading="lazy"
                          decoding="async"
                          onError={() =>
                            setUnavailablePlotKeys((current) =>
                              current.includes(plot.key)
                                ? current
                                : [...current, plot.key],
                            )
                          }
                        />
                      </a>
                      <figcaption>
                        <strong>{plot.title}</strong>
                        <span>{plot.description}</span>
                      </figcaption>
                    </figure>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      )}
      {structures.length > 0 && (
        <p className="profile-caveat">
          Predicted protein structures are computational AlphaFold2 models
          rather than experimentally determined structures. Coordinates (.pdb)
          and diagnostic plots (.png) are delivered via allowlisted API
          endpoints without interactive 3D rendering.
        </p>
      )}
    </ProfileSection>
  );
}

function InteractionInformation({ interactions }) {
  const [search, setSearch] = useState("");
  const [sourceFilter, setSourceFilter] = useState("");
  const [sortOrder, setSortOrder] = useState("score-desc");
  const sources = useMemo(
    () =>
      [...new Set(interactions.map((interaction) => interaction.source_database))]
        .filter(Boolean)
        .sort((left, right) => left.localeCompare(right)),
    [interactions],
  );
  const visibleInteractions = useMemo(() => {
    const query = search.trim().toLocaleLowerCase();
    return interactions
      .filter((interaction) => {
        if (sourceFilter && interaction.source_database !== sourceFilter) {
          return false;
        }
        if (!query) {
          return true;
        }
        return [
          interaction.id,
          interaction.partner_name,
          interaction.partner_uniprot,
        ].some((value) => String(value ?? "").toLocaleLowerCase().includes(query));
      })
      .sort((left, right) => {
        if (sortOrder === "record-asc") {
          return left.id - right.id;
        }
        const scoreDifference = left.combined_score - right.combined_score;
        return sortOrder === "score-asc"
          ? scoreDifference || left.id - right.id
          : -scoreDifference || left.id - right.id;
      });
  }, [interactions, search, sourceFilter, sortOrder]);

  return (
    <ProfileSection
      id="protein-interactions"
      title="Protein interactions"
      description="Search and filter the interaction records returned for this TF. STRING combined scores and FunCoup PPVs are source-specific measures."
      count={interactions.length}
      emptyMessage="No protein interactions are recorded for this transcription factor."
    >
      <div className="interaction-controls">
        <label>
          Search partner or record ID
          <input
            type="search"
            className={search ? "interaction-filter-selected" : undefined}
            value={search}
            onChange={(event) => setSearch(event.target.value)}
            placeholder="Search name, identifier, or ID"
          />
        </label>
        <label>
          Source database
          <select
            className={sourceFilter ? "interaction-filter-selected" : undefined}
            value={sourceFilter}
            onChange={(event) => setSourceFilter(event.target.value)}
          >
            <option value="">All sources</option>
            {sources.map((source) => (
              <option value={source} key={source}>
                {source}
              </option>
            ))}
          </select>
        </label>
        <label>
          Sort records
          <select
            className={sortOrder !== "score-desc" ? "interaction-filter-selected" : undefined}
            value={sortOrder}
            onChange={(event) => setSortOrder(event.target.value)}
          >
            <option value="score-desc">Combined score: high to low</option>
            <option value="score-asc">Combined score: low to high</option>
            <option value="record-asc">Record ID: low to high</option>
          </select>
        </label>
      </div>
      <p className="interaction-result-count" role="status" aria-live="polite">
        Showing {visibleInteractions.length} of {interactions.length} interaction records
      </p>
      {visibleInteractions.length > 0 ? (
        <div
          className="profile-table-wrap"
          role="region"
          aria-label="Interaction records table; scroll horizontally to view all columns"
          tabIndex={0}
        >
          <table className="profile-table interaction-table">
            <caption>
              One row per interaction API record. Records are shown as supplied
              and are not deduplicated.
            </caption>
            <thead>
              <tr>
                <th scope="col">Record ID</th>
                <th scope="col">Partner</th>
                <th scope="col">Partner identifier</th>
                <th scope="col">Source</th>
                <th scope="col">Combined score / PPV</th>
                <th scope="col">Experimental</th>
                <th scope="col">Database</th>
                <th scope="col">Text mining</th>
                <th scope="col">Coexpression</th>
                <th scope="col">Validation</th>
                <th scope="col">Notes</th>
              </tr>
            </thead>
            <tbody>
              {visibleInteractions.map((interaction) => (
                <tr key={interaction.id}>
                  <td>{interaction.id}</td>
                  <td>{displayValue(interaction.partner_name)}</td>
                  <td className="identifier-value">
                    {displayValue(interaction.partner_uniprot)}
                  </td>
                  <td>{displayValue(interaction.source_database)}</td>
                  <td>{displayValue(interaction.combined_score)}</td>
                  <td>{displayValue(interaction.experimental_score)}</td>
                  <td>{displayValue(interaction.database_score)}</td>
                  <td>{displayValue(interaction.textmining_score)}</td>
                  <td>{displayValue(interaction.coexpression_score)}</td>
                  <td>{displayValue(interaction.validation_status)}</td>
                  <td>{displayValue(interaction.notes)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <p className="profile-empty">
          No interaction records match the current search and source filter.
        </p>
      )}
      {interactions.length > 0 && (
        <p className="profile-caveat">
          Filters and sorting operate on this profile's complete interaction
          array in the full-dossier API response. Cytoscape images are shown
          separately as static visuals; this table does not interpret them or
          infer network edges.
        </p>
      )}
    </ProfileSection>
  );
}

function CytoscapeInformation({ tfId }) {
  const [unavailableImages, setUnavailableImages] = useState([]);
  const networks = cytoscapeNetworksByTfId[tfId] || [];
  const availableNetworks = networks.filter(
    (network) => !unavailableImages.includes(network.fileName),
  );

  return (
    <ProfileSection
      id="cytoscape-network-visualisation"
      title="Cytoscape Network Visualisation"
      description="Static raster visualisations from the archived Cytoscape assets; these images are not interactive networks."
      count={availableNetworks.length}
      emptyMessage="No verified Cytoscape network image is available for this transcription factor."
    >
      <div className="cytoscape-network-grid">
        {availableNetworks.map((network) => (
          <figure className="cytoscape-network-figure" key={network.fileName}>
            <a
              className="cytoscape-network-original"
              href={network.imageUrl}
              target="_blank"
              rel="noreferrer"
              aria-label={`Open original-resolution Cytoscape image for ${network.sourcePackage}`}
            >
              <img
                src={network.imageUrl}
                alt={`Static Cytoscape network visualisation for the ${network.sourcePackage} source package`}
                loading="lazy"
                decoding="async"
                onError={() =>
                  setUnavailableImages((current) =>
                    current.includes(network.fileName)
                      ? current
                      : [...current, network.fileName],
                  )
                }
              />
            </a>
            <figcaption>
              <span>{network.caption}</span>
              <span>{network.attribution}</span>
            </figcaption>
          </figure>
        ))}
      </div>
      {availableNetworks.length > 0 && (
        <p className="profile-caveat">
          These static images represent source-package visualisations. They do
          not provide structured interaction data or independent experimental
          validation of direct physical binding.
        </p>
      )}
    </ProfileSection>
  );
}

function TargetInformation({ targets }) {
  return (
    <ProfileSection
      id="target-genes"
      title="Target genes"
      count={targets.length}
      emptyMessage="No target genes are linked to this transcription factor."
    >
      <div className="profile-record-grid">
        {targets.map((target) => (
          <article className="profile-record-card" key={target.id}>
            <h3>{displayValue(target.gene_symbol)}</h3>
            <dl className="profile-facts compact-facts">
              <Field label="Target record ID">{target.id}</Field>
              <Field label="Plant record ID">
                {displayValue(target.plant_id)}
              </Field>
              <Field label="Description">
                {displayValue(target.description)}
              </Field>
            </dl>
          </article>
        ))}
      </div>
      {targets.length > 0 && (
        <p className="profile-caveat">
          Target-association regulation and evidence fields are not included in
          the current profile response.
        </p>
      )}
    </ProfileSection>
  );
}

function PathwayInformation({ pathways }) {
  return (
    <ProfileSection
      id="pathways"
      title="Biological pathways"
      count={pathways.length}
      emptyMessage="No pathways are linked to this transcription factor."
    >
      <div className="profile-record-grid">
        {pathways.map((pathway) => (
          <article className="profile-record-card" key={pathway.id}>
            <h3>{displayValue(pathway.pathway_name)}</h3>
            <dl className="profile-facts compact-facts">
              <Field label="Pathway record ID">{pathway.id}</Field>
              <Field label="Pathway type">
                {displayValue(pathway.pathway_type)}
              </Field>
            </dl>
          </article>
        ))}
      </div>
      {pathways.length > 0 && (
        <p className="profile-caveat">
          Pathway-association notes are not included in the current profile
          response.
        </p>
      )}
    </ProfileSection>
  );
}

export function TranscriptionFactorProfile() {
  const { tfId } = useParams();
  const location = useLocation();
  const numericId = Number(tfId);
  const validId = Number.isSafeInteger(numericId) && numericId > 0;
  const loadProfile = useCallback(
    (signal) =>
      validId
        ? getTranscriptionFactorProfile(numericId, { signal })
        : Promise.resolve(null),
    [numericId, validId],
  );
  const profileResource = useApiResource(loadProfile);
  const catalogueLocation = location.state?.from || "/transcription-factors";

  if (!validId || (profileResource.status === "success" && !profileResource.data)) {
    return (
      <main className="page-shell">
        <PageHeading eyebrow="Atlas record" title="Transcription factor not found" />
        <Link className="secondary-button" to={catalogueLocation}>
          Back to TF catalogue
        </Link>
      </main>
    );
  }

  if (profileResource.status === "loading") {
    return (
      <main className="page-shell">
        <PageHeading eyebrow="Atlas record" title="Loading TF profile" />
        <LoadingState label="Loading transcription factor profile" />
      </main>
    );
  }

  if (profileResource.status === "error") {
    const notFound = profileResource.error?.status === 404;
    return (
      <main className="page-shell">
        <PageHeading
          eyebrow={`Atlas record ${numericId}`}
          title={notFound ? "Transcription factor not found" : "Profile unavailable"}
        />
        {notFound ? (
          <div className="request-state">
            <div>
              <p>
                The API has no transcription factor record with database ID{" "}
                {numericId}.
              </p>
            </div>
            <Link className="secondary-button" to={catalogueLocation}>
              Back to TF catalogue
            </Link>
          </div>
        ) : (
          <ErrorState
            error={profileResource.error}
            onRetry={profileResource.retry}
            title="Could not load this transcription factor"
          />
        )}
      </main>
    );
  }

  const profile = profileResource.data;
  const correctedCdf3Sequence =
    profile.id === 5
      ? (profile.sequences || []).find(
          (sequence) =>
            sequence.accession === "Q8LFV3" &&
            sequence.sequence_length === 448,
        )
      : undefined;
  const showStringNetwork = shouldShowStringNetwork({
    tfId: profile.id,
    tfName: profile.tf_name,
    centralAccession: correctedCdf3Sequence?.accession,
  });
  const stressCount = profile.stresses?.length || 0;
  const papersCount = profile.papers?.length || 0;
  const identifiersCount = profile.identifiers?.length || 0;
  const sequencesCount = profile.sequences?.length || 0;
  const structuresCount = profile.structures?.length || 0;
  const interactionsCount = profile.interactions?.length || 0;
  const targetsCount = profile.targets?.length || 0;
  const pathwaysCount = profile.pathways?.length || 0;

  return (
    <main className="page-shell profile-shell">
      <Link className="profile-back-link" to={catalogueLocation}>
        ← Back to TF catalogue
      </Link>
      <PageHeading
        eyebrow={`Transcription factor · database ID ${profile.id}`}
        title={profile.tf_name || "Name unavailable"}
        description={
          profile.plant
            ? [
                profile.plant.common_name,
                profile.plant.scientific_name,
              ]
                .filter(Boolean)
                .filter((name, index, names) => names.indexOf(name) === index)
                .join(" — ")
            : "Plant information is not recorded."
        }
      >
        {profile.family?.name && (
          <span className="profile-family-badge">{profile.family.name}</span>
        )}
      </PageHeading>

      <nav className="profile-section-nav" aria-label="Profile sections">
        <a href="#basic-information">Overview</a>
        <a href="#stress-responses">Stress</a>
        <a href="#publications">Publications</a>
        <a href="#identifiers">Identifiers</a>
        <a href="#protein-sequence">Sequence</a>
        <a href="#alphafold-structures">Structure</a>
        <a href="#protein-interactions">Interactions</a>
        {showStringNetwork && (
          <a href="#string-protein-interaction-network">STRING network</a>
        )}
        <a href="#cytoscape-network-visualisation">Cytoscape images</a>
        <a href="#target-genes">Targets</a>
        <a href="#pathways">Pathways</a>
      </nav>

      <div className="profile-sections">
        <BasicInformation profile={profile} />
        <StressInformation stresses={profile.stresses || []} />
        <PublicationInformation papers={profile.papers || []} />
        <IdentifierInformation identifiers={profile.identifiers || []} />
        <SequenceInformation
          sequences={profile.sequences || []}
          cdf3SequenceId={correctedCdf3Sequence?.id}
          tfName={profile.tf_name}
        />
        <StructureInformation
          key={`structures-${profile.id}`}
          structures={profile.structures || []}
          hasCorrectedCdf3Sequence={Boolean(correctedCdf3Sequence)}
        />
        <InteractionInformation interactions={profile.interactions || []} />
        {showStringNetwork && (
          <StringNetworkSection
            interactions={profile.interactions || []}
            tfId={profile.id}
            tfName={profile.tf_name}
            centralAccession={correctedCdf3Sequence?.accession}
          />
        )}
        <CytoscapeInformation key={profile.id} tfId={profile.id} />
        <TargetInformation targets={profile.targets || []} />
        <PathwayInformation pathways={profile.pathways || []} />
      </div>
    </main>
  );
}
