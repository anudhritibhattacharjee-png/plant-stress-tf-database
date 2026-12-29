import assert from "node:assert/strict";
import test from "node:test";

import { resolveApiAssetUrl } from "../src/services/apiClient.js";
import {
  formatPtmValue,
  getStructurePlotGroups,
  isComputedStructure,
  isPendingStructure,
} from "../src/services/atlasApi.js";

test("resolveApiAssetUrl handles local proxy and remote API base URLs safely", () => {
  assert.equal(
    resolveApiAssetUrl("/api/structures/1/assets/pdb", "/api"),
    "/api/structures/1/assets/pdb",
  );
  assert.equal(
    resolveApiAssetUrl(
      "/api/structures/1/assets/pae",
      "https://api.example.invalid/api",
    ),
    "https://api.example.invalid/api/structures/1/assets/pae",
  );
  assert.equal(
    resolveApiAssetUrl("https://api.example.invalid/api/structures/1/assets/pdb"),
    "https://api.example.invalid/api/structures/1/assets/pdb",
  );
});

test("resolveApiAssetUrl rejects raw filesystem paths and unsafe schemes", () => {
  assert.equal(
    resolveApiAssetUrl(
      "AlphaFold -20261008T053401Z-1-001/AlphaFold/AHL10_f311a/model.pdb",
    ),
    null,
  );
  assert.equal(resolveApiAssetUrl("javascript:alert(1)"), null);
  assert.equal(resolveApiAssetUrl("//untrusted.example/model.pdb"), null);
  assert.equal(resolveApiAssetUrl(null), null);
  assert.equal(resolveApiAssetUrl("   "), null);
});

test("formatPtmValue formats numeric pTM and avoids zero fabrication when null", () => {
  assert.equal(
    formatPtmValue({ validation_status: "Computed", ptm: 0.43 }),
    "0.43",
  );
  assert.equal(
    formatPtmValue({ validation_status: "Computed", ptm: 0.4 }),
    "0.40",
  );
  assert.equal(
    formatPtmValue({ validation_status: "Pending Recomputation", ptm: null }),
    "Pending recomputation",
  );
  assert.equal(
    formatPtmValue({ validation_status: "Computed", ptm: null }),
    "Not recorded",
  );
});

test("isComputedStructure and isPendingStructure distinguish statuses", () => {
  assert.equal(isComputedStructure({ validation_status: "Computed" }), true);
  assert.equal(isComputedStructure({ validation_status: "Verified" }), true);
  assert.equal(
    isComputedStructure({ validation_status: "Pending Recomputation" }),
    false,
  );
  assert.equal(
    isPendingStructure({ validation_status: "Pending Recomputation" }),
    true,
  );
  assert.equal(isPendingStructure({ validation_status: "Computed" }), false);
});

test("getStructurePlotGroups deduplicates ranked suite plots and handles missing assets", () => {
  const structures = [
    {
      id: 1,
      model_identifier: "AHL10_f311a",
      validation_status: "Computed",
      pae_image_url: "/api/structures/1/assets/pae",
      plddt_image_url: "/api/structures/1/assets/plddt",
      coverage_image_url: null,
    },
    {
      id: 2,
      model_identifier: "AHL10_f311a",
      validation_status: "Computed",
      pae_image_url: "/api/structures/2/assets/pae",
      plddt_image_url: "/api/structures/2/assets/plddt",
      coverage_image_url: null,
    },
  ];

  const groups = getStructurePlotGroups(structures, "/api");
  assert.equal(groups.length, 1);
  assert.equal(groups[0].modelIdentifier, "AHL10_f311a");
  assert.equal(groups[0].plots.length, 3);
  assert.equal(groups[0].plots[0].url, "/api/structures/1/assets/pae");
  assert.equal(groups[0].plots[1].url, "/api/structures/1/assets/plddt");
  assert.equal(groups[0].plots[2].url, null);
});

test("getStructurePlotGroups excludes Pending Recomputation CDF3 records", () => {
  const pendingStructures = [
    {
      id: 41,
      model_identifier: "CDF3_8413b",
      validation_status: "Pending Recomputation",
      pae_image_url: "/api/structures/41/assets/pae",
      plddt_image_url: "/api/structures/41/assets/plddt",
      coverage_image_url: "/api/structures/41/assets/coverage",
    },
  ];

  assert.deepEqual(getStructurePlotGroups(pendingStructures, "/api"), []);
});
