import assert from "node:assert/strict";
import test from "node:test";

import {
  buildStringNetworkModel,
  layoutStringNetwork,
  shouldShowStringNetwork,
  STRING_NETWORK_ATTRIBUTION,
  STRING_NETWORK_SOURCE,
  STRING_NETWORK_SECTION_TITLE,
} from "../src/data/stringNetwork.js";

import {
  expectedScores,
  verifiedCdf3Interactions,
} from "./string-network-fixtures.js";

test("builds the CDF3 STRING model with Q8LFV3 central and ten verified edges", () => {
  const model = buildStringNetworkModel({
    interactions: verifiedCdf3Interactions,
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });

  assert.equal(model.applicable, true);
  assert.equal(model.central.name, "CDF3");
  assert.equal(model.central.accession, "Q8LFV3");
  assert.equal(model.edges.length, 10);
  assert.equal(model.partners.length, 10);
  assert.equal(
    model.edges.every(
      (edge) =>
        edge.sourceDatabase === "STRING" &&
        edge.tfId === undefined &&
        edge.validationStatus === "Verified",
    ),
    true,
  );
});

test("uses actual partner names and combined STRING scores", () => {
  const model = buildStringNetworkModel({
    interactions: verifiedCdf3Interactions,
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });
  const byPartner = new Map(model.edges.map((edge) => [edge.partnerName, edge]));

  assert.equal(byPartner.size, expectedScores.size);
  for (const [partnerName, combinedScore] of expectedScores) {
    assert.equal(byPartner.get(partnerName)?.combinedScore, combinedScore);
  }
});

test("filters non-STRING and non-verified interaction records", () => {
  const mixedInteractions = [
    ...verifiedCdf3Interactions,
    {
      id: 999,
      tf_id: 5,
      partner_name: "NONSTRING",
      partner_uniprot: "X0X0X0",
      combined_score: 0.999,
      source_database: "FunCoup",
      validation_status: "Verified",
    },
    {
      id: 998,
      tf_id: 5,
      partner_name: "PENDING_PARTNER",
      partner_uniprot: "P00000",
      combined_score: 0.999,
      source_database: "STRING",
      validation_status: "Pending Recomputation",
    },
  ];

  const model = buildStringNetworkModel({
    interactions: mixedInteractions,
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });

  assert.equal(model.edges.length, 10);
  assert.equal(
    model.edges.some((edge) => edge.partnerName === "NONSTRING"),
    false,
  );
  assert.equal(
    model.edges.some((edge) => edge.partnerName === "PENDING_PARTNER"),
    false,
  );
});

test("returns a graceful empty state when STRING data is missing", () => {
  const emptyModel = buildStringNetworkModel({
    interactions: [],
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });

  assert.equal(emptyModel.applicable, true);
  assert.equal(emptyModel.edges.length, 0);
  assert.equal(emptyModel.partners.length, 0);
  assert.match(emptyModel.emptyMessage, /No verified STRING interactions/);
});

test("does not apply to other transcription factors or central accessions", () => {
  assert.equal(
    shouldShowStringNetwork({
      tfId: 6,
      tfName: "OTHER",
      centralAccession: "Q8LFV3",
    }),
    false,
  );
  assert.equal(
    shouldShowStringNetwork({
      tfId: 5,
      tfName: "CDF3",
      centralAccession: "Q9LZP7",
    }),
    false,
  );

  const otherModel = buildStringNetworkModel({
    interactions: verifiedCdf3Interactions,
    tfId: 6,
    tfName: "OTHER",
    centralAccession: "Q8LFV3",
  });

  assert.equal(otherModel.applicable, false);
  assert.equal(otherModel.edges.length, 0);
  assert.equal(otherModel.central, null);
});

test("lays out ten distinct partner positions around the central network", () => {
  const model = buildStringNetworkModel({
    interactions: verifiedCdf3Interactions,
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });
  const layout = layoutStringNetwork(model.edges);

  assert.equal(layout.length, 10);
  assert.equal(
    new Set(layout.map((node) => `${node.partnerX},${node.partnerY}`)).size,
    10,
  );
  for (const node of layout) {
    assert.ok(node.partnerX > 0 && node.partnerX < 900);
    assert.ok(node.partnerY > 0 && node.partnerY < 650);
    assert.ok(
      Math.hypot(node.partnerX - node.edgeX2, node.partnerY - node.edgeY2) > 0,
    );
    assert.ok(Number.isFinite(node.labelX));
    assert.ok(Number.isFinite(node.labelY));
  }
});

test("labels STRING separately from Cytoscape and binding evidence", () => {
  assert.equal(STRING_NETWORK_SOURCE, "STRING");
  assert.match(STRING_NETWORK_SECTION_TITLE, /STRING/);
  assert.match(STRING_NETWORK_ATTRIBUTION, /not a Cytoscape export/);
  assert.match(STRING_NETWORK_ATTRIBUTION, /not prove direct physical binding/);
});