import { useMemo } from "react";
import { ProfileSection } from "./ProfileSection.jsx";
import {
  buildStringNetworkModel,
  layoutStringNetwork,
  STRING_NETWORK_ATTRIBUTION,
  STRING_NETWORK_SECTION_TITLE,
} from "../data/stringNetwork.js";

function formatScore(value) {
  return typeof value === "number" && Number.isFinite(value)
    ? value.toFixed(3)
    : "Not recorded";
}

function StringNetworkDiagram({ model }) {
  const nodes = useMemo(() => layoutStringNetwork(model.edges), [model.edges]);
  const scores = model.edges.map((edge) => edge.combinedScore);
  const minScore = Math.min(...scores);
  const maxScore = Math.max(...scores);
  const scoreRange = maxScore - minScore || 1;

  return (
    <div className="string-network-diagram-wrap">
      <svg
        className="string-network-diagram"
        viewBox="0 0 900 650"
        role="img"
        aria-label={`STRING interaction network for ${model.central.name} (${model.central.accession}) with ${model.edges.length} partner proteins.`}
      >
        <title>
          {`STRING protein-association network for ${model.central.name} (${model.central.accession}) with ${model.edges.length} interaction edges.`}
        </title>
        <desc>
          {`CDF3 is central. The network shows ${model.edges.length} verified STRING partner edges. Edge thickness and opacity encode combined STRING scores from ${minScore.toFixed(3)} to ${maxScore.toFixed(3)}. This is protein-association evidence, not proof of direct physical binding.`}
        </desc>
        {nodes.map((node) => {
          const relativeScore = (node.combinedScore - minScore) / scoreRange;
          const strokeWidth = 1.6 + relativeScore * 6.4;
          const strokeOpacity = 0.45 + relativeScore * 0.4;

          return (
            <line
              key={node.id}
              className="string-network-edge"
              x1={node.edgeX1}
              y1={node.edgeY1}
              x2={node.edgeX2}
              y2={node.edgeY2}
              strokeWidth={strokeWidth}
              strokeOpacity={strokeOpacity}
            >
              <title>
                {`${model.central.name} (${model.central.accession}) \u2194 ${node.partnerName} (${node.partnerUniprot || "accession not recorded"}): combined STRING score ${formatScore(node.combinedScore)}.`}
              </title>
            </line>
          );
        })}
        {nodes.map((node) => (
          <g className="string-network-partner" key={node.id}>
            <circle
              cx={node.partnerX}
              cy={node.partnerY}
              r="40"
            >
              <title>
                {`${node.partnerName} (${node.partnerUniprot || "accession not recorded"}). Combined STRING score ${formatScore(node.combinedScore)}.`}
              </title>
            </circle>
            <text
              x={node.labelX}
              y={node.labelY - 12}
              textAnchor={node.labelAnchor}
              dominantBaseline="middle"
            >
              {node.partnerName}
            </text>
            <text
              className="string-network-accession"
              x={node.labelX}
              y={node.labelY + 14}
              textAnchor={node.labelAnchor}
              dominantBaseline="middle"
            >
              {node.partnerUniprot || "Accession not recorded"}
            </text>
          </g>
        ))}
        <g className="string-network-central">
          <circle cx="450" cy="325" r="72">
            <title>
              {`CDF3 (${model.central.accession}). Central protein in this STRING network.`}
            </title>
          </circle>
          <text x="450" y="318" textAnchor="middle" dominantBaseline="middle">
            CDF3
          </text>
          <text
            x="450"
            y="342"
            className="string-network-central-accession"
            textAnchor="middle"
            dominantBaseline="middle"
          >
            {model.central.accession}
          </text>
        </g>
      </svg>
      <div className="string-network-legend">
        <p>
          <strong>Edge weight:</strong> combined STRING score{" "}
          {minScore.toFixed(3)}-{maxScore.toFixed(3)}.
        </p>
        <p>
          <strong>Central node:</strong> {model.central.name} ({model.central.accession}).
        </p>
      </div>
    </div>
  );
}

export function StringNetworkSection({
  interactions,
  tfId,
  tfName,
  centralAccession,
}) {
  const model = useMemo(
    () =>
      buildStringNetworkModel({
        interactions,
        tfId,
        tfName,
        centralAccession,
      }),
    [interactions, tfId, tfName, centralAccession],
  );

  if (!model.applicable) {
    return null;
  }

  const sourceFile = model.edges[0]?.sourceFile;
  const maxScore = Math.max(...model.edges.map((edge) => edge.combinedScore), 0);

  return (
    <ProfileSection
      id="string-protein-interaction-network"
      title={STRING_NETWORK_SECTION_TITLE}
      description="Data-driven view of the verified STRING protein-association records for the current CDF3/Q8LFV3 protein. This section is separate from the Cytoscape asset section."
      count={model.edges.length}
      emptyMessage={model.emptyMessage}
    >
      <div className="string-network-layout">
        <StringNetworkDiagram model={model} />
        <div className="string-network-aside">
          <p className="string-network-source">
            <strong>Source:</strong> STRING protein-association evidence. The{" "}
            {model.edges.length} CDF3-centric records are supplied by the existing
            full-dossier API and are filtered to verified STRING interactions.
          </p>
          {sourceFile && (
            <p className="string-network-source-file">
              Source file: <code>{sourceFile}</code>
            </p>
          )}
          <div className="string-network-legend">
            <p>
              <strong>Edge weight:</strong> combined STRING score.
            </p>
            <p>
              <strong>Central node:</strong> {model.central.name} ({model.central.accession}).
            </p>
            <p>{STRING_NETWORK_ATTRIBUTION}</p>
          </div>
        </div>
      </div>

      <div className="string-network-mobile-list">
        {model.edges.map((edge) => (
          <div className="string-network-mobile-row" key={edge.id}>
            <div className="string-network-mobile-identity">
              <strong>{edge.partnerName}</strong>
              <span>{edge.partnerUniprot || "Accession not recorded"}</span>
            </div>
            <div className="string-network-mobile-score">
              <span>{formatScore(edge.combinedScore)}</span>
              <span
                className="string-network-score-bar"
                style={{
                  width: `${maxScore > 0
                    ? Math.min(100, (edge.combinedScore / maxScore) * 100)
                    : 0}%`,
                }}
              />
            </div>
          </div>
        ))}
      </div>

      <div className="profile-table-wrap string-network-table-wrap">
        <table className="profile-table string-network-table">
          <caption>
            STRING protein-association edges for CDF3 (Q8LFV3). Scores are STRING
            combined/evidence scores, not experimental binding assays.
          </caption>
          <thead>
            <tr>
              <th scope="col">Partner</th>
              <th scope="col">UniProt</th>
              <th scope="col">Combined</th>
              <th scope="col">Experimental</th>
              <th scope="col">Database</th>
              <th scope="col">Text mining</th>
              <th scope="col">Coexpression</th>
              <th scope="col">Source</th>
              <th scope="col">Validation</th>
            </tr>
          </thead>
          <tbody>
            {model.edges.map((edge) => (
              <tr key={edge.id}>
                <td>{edge.partnerName}</td>
                <td className="identifier-value">
                  {edge.partnerUniprot || "Not recorded"}
                </td>
                <td>{formatScore(edge.combinedScore)}</td>
                <td>{formatScore(edge.experimentalScore)}</td>
                <td>{formatScore(edge.databaseScore)}</td>
                <td>{formatScore(edge.textminingScore)}</td>
                <td>{formatScore(edge.coexpressionScore)}</td>
                <td>{edge.sourceDatabase}</td>
                <td>{edge.validationStatus}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <p className="profile-caveat">
        This network represents STRING protein-association evidence, not
        experimentally proven direct physical binding. Combined scores and
        evidence columns are STRING scores, not independent validation.
      </p>
      <p className="profile-caveat">
        This STRING network is separate from the Cytoscape Network Visualisation
        section. No verified CDF3 Cytoscape export is available, so that section
        remains empty.
      </p>
    </ProfileSection>
  );
}