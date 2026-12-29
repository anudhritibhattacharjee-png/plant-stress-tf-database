export const STRING_NETWORK_TF_ID = 5;
export const STRING_NETWORK_TF_NAME = "CDF3";
export const STRING_NETWORK_CENTRAL_ACCESSION = "Q8LFV3";
export const STRING_NETWORK_SOURCE = "STRING";
export const STRING_NETWORK_SECTION_TITLE = "STRING Protein Interaction Network";
export const STRING_NETWORK_EMPTY_MESSAGE =
  "No verified STRING interactions are recorded for this transcription factor.";
export const STRING_NETWORK_ATTRIBUTION =
  "Source: STRING protein-association evidence. This is not a Cytoscape export and does not prove direct physical binding.";

export function shouldShowStringNetwork({ tfId, tfName, centralAccession } = {}) {
  return (
    Number(tfId) === STRING_NETWORK_TF_ID &&
    tfName === STRING_NETWORK_TF_NAME &&
    centralAccession === STRING_NETWORK_CENTRAL_ACCESSION
  );
}

export function buildStringNetworkModel({
  interactions = [],
  tfId,
  tfName,
  centralAccession,
} = {}) {
  if (!shouldShowStringNetwork({ tfId, tfName, centralAccession })) {
    return {
      applicable: false,
      edges: [],
      partners: [],
      central: null,
      emptyMessage: STRING_NETWORK_EMPTY_MESSAGE,
      attribution: STRING_NETWORK_ATTRIBUTION,
    };
  }

  const edges = (interactions || [])
    .filter(
      (interaction) =>
        interaction &&
        interaction.source_database === STRING_NETWORK_SOURCE &&
        Number(interaction.tf_id) === STRING_NETWORK_TF_ID &&
        interaction.validation_status === "Verified",
    )
    .map((interaction) => ({
      id: interaction.id,
      partnerName: interaction.partner_name,
      partnerUniprot: interaction.partner_uniprot || null,
      combinedScore: interaction.combined_score,
      experimentalScore: interaction.experimental_score ?? null,
      databaseScore: interaction.database_score ?? null,
      textminingScore: interaction.textmining_score ?? null,
      coexpressionScore: interaction.coexpression_score ?? null,
      sourceDatabase: interaction.source_database,
      sourceFile: interaction.source_file || null,
      stringImagePath: interaction.string_image_path || null,
      validationStatus: interaction.validation_status,
      notes: interaction.notes || null,
    }))
    .sort(
      (left, right) =>
        right.combinedScore - left.combinedScore ||
        left.partnerName.localeCompare(right.partnerName),
    );

  const partners = [];
  const partnerKeys = new Set();

  for (const edge of edges) {
    const key = edge.partnerUniprot || edge.partnerName;
    if (partnerKeys.has(key)) {
      continue;
    }
    partnerKeys.add(key);
    partners.push({
      key,
      name: edge.partnerName,
      uniprot: edge.partnerUniprot,
      combinedScore: edge.combinedScore,
    });
  }

  return {
    applicable: true,
    edges,
    partners,
    central: {
      name: tfName,
      accession: centralAccession,
      tfId: Number(tfId),
    },
    emptyMessage: STRING_NETWORK_EMPTY_MESSAGE,
    attribution: STRING_NETWORK_ATTRIBUTION,
  };
}

export function layoutStringNetwork(
  edges,
  {
    width = 900,
    height = 650,
    centerX = width / 2,
    centerY = height / 2,
    centralRadius = 72,
    partnerRadius = 40,
    ringRadius = 220,
  } = {},
) {
  if (!edges.length) {
    return [];
  }

  const angleStep = (Math.PI * 2) / edges.length;
  const startAngle = -Math.PI / 2;

  return edges.map((edge, index) => {
    const angle = startAngle + index * angleStep;
    const cos = Math.cos(angle);
    const sin = Math.sin(angle);
    const partnerX = centerX + cos * ringRadius;
    const partnerY = centerY + sin * ringRadius;

    return {
      ...edge,
      angle,
      partnerX,
      partnerY,
      edgeX1: centerX + cos * centralRadius,
      edgeY1: centerY + sin * centralRadius,
      edgeX2: centerX + cos * (ringRadius - partnerRadius),
      edgeY2: centerY + sin * (ringRadius - partnerRadius),
      labelX: centerX + cos * (ringRadius + 58),
      labelY: centerY + sin * (ringRadius + 58),
      labelAnchor:
        Math.abs(cos) > 0.7 ? (cos > 0 ? "start" : "end") : "middle",
      labelBaseline:
        Math.abs(sin) > 0.7 ? (sin > 0 ? "hanging" : "auto") : "middle",
    };
  });
}