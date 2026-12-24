import { Link } from "react-router-dom";
import { PageHeading } from "../components/PageHeading.jsx";

const coverageAreas = [
  {
    title: "Transcription factors",
    description:
      "Study records describing plant transcription factors and their reported stress-response roles.",
  },
  {
    title: "Plants and families",
    description:
      "Plant species and transcription factor family classifications associated with records.",
  },
  {
    title: "Stress conditions",
    description:
      "Reported abiotic and biotic stress conditions, including records that cover multiple conditions.",
  },
  {
    title: "Targets and pathways",
    description:
      "Target-gene and biological-pathway associations where these are available in the source records.",
  },
  {
    title: "Protein sequences",
    description:
      "FASTA-derived protein sequence records with identifiers and sequence provenance.",
  },
  {
    title: "Protein structures",
    description:
      "Structure records and prediction-status metadata; computational predictions are not experimental structures.",
  },
  {
    title: "Protein interactions",
    description:
      "Interaction records from source databases, with source-specific scores and evidence fields.",
  },
  {
    title: "Research publications",
    description:
      "Bibliographic records associated with transcription-factor studies, including DOI links where available.",
  },
];

export function AboutPage() {
  return (
    <main className="page-shell about-page">
      <PageHeading
        eyebrow="About this research resource"
        title="About the Atlas"
        description="The Plant Stress Transcription Factor Database brings together study-level records to help researchers explore reported links between plant transcription factors and stress responses."
      />

      <div className="about-content">
        <section className="about-section" aria-labelledby="about-purpose-title">
          <p className="eyebrow">Purpose and scope</p>
          <h2 id="about-purpose-title">Explore plant stress-response research</h2>
          <p>
            Transcription factors regulate the expression of genes and are
            studied for their roles in how plants respond to environmental and
            biological challenges. This Atlas is a database-backed research
            resource for exploring those reported relationships across
            published studies.
          </p>
          <p>
            It connects transcription-factor study records with plant species,
            families, stress conditions, target genes, pathways, protein
            sequences, structure metadata, interaction records, and scientific
            publications. Its coverage reflects the data assembled for this
            project; it is not intended to represent every plant
            transcription factor or stress response.
          </p>
          <nav className="about-explore-links" aria-label="Explore the Atlas">
            <Link to="/">Dashboard and current statistics</Link>
            <Link to="/transcription-factors">Transcription factor catalogue</Link>
            <Link to="/search">Global search</Link>
            <Link to="/publications">Research publications</Link>
          </nav>
        </section>

        <section className="about-section" aria-labelledby="about-coverage-title">
          <p className="eyebrow">Database coverage</p>
          <h2 id="about-coverage-title">Types of records in the Atlas</h2>
          <p>
            The database links these record types where source information is
            available. A study record or association should not be assumed to
            represent a unique gene or protein.
          </p>
          <div className="about-coverage-grid">
            {coverageAreas.map((area) => (
              <article className="about-coverage-card" key={area.title}>
                <h3>{area.title}</h3>
                <p>{area.description}</p>
              </article>
            ))}
          </div>
          <p className="about-dashboard-link">
            <Link to="/">View current database statistics on the dashboard</Link>
          </p>
        </section>

        <section className="about-section" aria-labelledby="about-curation-title">
          <p className="eyebrow">Documented workflow</p>
          <h2 id="about-curation-title">Data collection and curation</h2>
          <ul className="about-detail-list">
            <li>
              The curated Excel workbook provided 61 base rows; the project
              documentation records two additional study entries in the HTML
              prototype.
            </li>
            <li>
              Original source text was retained where appropriate while
              entities and their relationships were normalized for database
              use.
            </li>
            <li>
              Identifiers that were missing or marked uncertain were retained
              with that status rather than being guessed or fabricated.
            </li>
            <li>
              FASTA records were ingested with sequence checks and provenance
              linking them to their source files and database records.
            </li>
          </ul>
          <p className="about-qualification">
            These statements describe the documented data workflow. They do
            not mean that every record or biological association has been
            independently or experimentally validated.
          </p>
        </section>

        <section className="about-section" aria-labelledby="about-resources-title">
          <p className="eyebrow">Methods and provenance</p>
          <h2 id="about-resources-title">Computational tools and data sources</h2>
          <div className="about-resource-grid">
            <article className="about-resource-card">
              <h3>Sequences and identifiers</h3>
              <p>
                Protein sequences are represented in FASTA files. UniProtKB,
                NCBI Gene, and other identifier authorities appear where
                referenced in the project records. Their presence does not
                imply that every identifier was independently checked against
                each authority.
              </p>
            </article>
            <article className="about-resource-card">
              <h3>Protein structure predictions</h3>
              <p>
                Documented local prediction runs used ColabFold with the
                AlphaFold2-pTM workflow. These are computational predictions,
                not experimentally determined structures. AlphaFold DB was
                consulted for a specific identity audit; it was not the source
                of all locally generated models.
              </p>
            </article>
            <article className="about-resource-card">
              <h3>Protein interactions</h3>
              <p>
                Interaction records were imported from STRING and FunCoup
                source data. Their scores and evidence fields are
                source-specific and should be interpreted in the context of
                the originating resource.
              </p>
            </article>
            <article className="about-resource-card">
              <h3>Network visualizations</h3>
              <p>
                Cytoscape assets are raster images for visual reference. They
                are not structured interaction datasets, and interaction
                records are not inferred from the images.
              </p>
            </article>
          </div>
        </section>

        <section
          className="about-section"
          aria-labelledby="about-limitations-title"
        >
          <p className="eyebrow">Interpret with care</p>
          <h2 id="about-limitations-title">Scientific limitations</h2>
          <ul className="about-detail-list">
            <li>
              Some identifiers are uncertain, unavailable, or incompletely
              verified; publication metadata and biological associations may
              also be incomplete.
            </li>
            <li>
              A database record may describe a study, a composite factor, or a
              family-level observation. Record totals are not necessarily
              counts of unique genes or proteins.
            </li>
            <li>
              Predicted protein structures are computational models and should
              not be treated as experimentally determined structures.
            </li>
            <li>
              STRING and FunCoup scores describe evidence according to their
              respective resources; they do not by themselves prove direct
              physical binding.
            </li>
            <li>
              Check scientific interpretations against the original
              publications and relevant source databases.
            </li>
          </ul>
          <aside className="about-cdf3-note" aria-label="CDF3 structure status">
            <h3>CDF3 structure status</h3>
            <p>
              The corrected CDF3 record uses accession Q8LFV3 and describes a
              448-amino-acid protein with a molecular weight of 49730.33 Da.
              Its five associated structure records remain Pending
              Recomputation; all five identify the mismatched Q9LZP7 input.
              No accepted Q8LFV3 structure is currently displayed.
            </p>
          </aside>
        </section>

        <section className="about-section" aria-labelledby="about-references-title">
          <p className="eyebrow">References and attribution</p>
          <h2 id="about-references-title">Follow the source literature</h2>
          <p>
            Publication records retain the bibliographic details available in
            the project data, with DOI links where supplied. For complete
            citations and year-based browsing, visit the{" "}
            <Link to="/publications">publications page</Link>. Missing
            bibliographic details are not filled in by inference.
          </p>
        </section>
      </div>
    </main>
  );
}
