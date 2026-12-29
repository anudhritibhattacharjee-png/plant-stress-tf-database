import assert from "node:assert/strict";
import test, { after, before } from "node:test";
import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { createServer } from "vite";
import { fileURLToPath } from "node:url";

import { verifiedCdf3Interactions } from "./string-network-fixtures.js";

const frontendRoot = fileURLToPath(new URL("..", import.meta.url));
const apiInteractions = verifiedCdf3Interactions.map(
  ({ source_file, string_image_path, ...interaction }) => interaction,
);
let server;

before(async () => {
  server = await createServer({
    root: frontendRoot,
    logLevel: "error",
    server: { middlewareMode: true },
    appType: "custom",
  });
});

after(async () => {
  await server?.close();
});

async function renderStringNetwork(props) {
  const module = await server.ssrLoadModule(
    "/src/components/StringNetworkSection.jsx",
  );
  return renderToStaticMarkup(createElement(module.StringNetworkSection, props));
}

test("renders the CDF3 STRING network with Q8LFV3 central and ten edges", async () => {
  const html = await renderStringNetwork({
    interactions: apiInteractions,
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });

  assert.match(html, /STRING Protein Interaction Network/);
  assert.match(html, /Q8LFV3/);
  assert.match(html, />CDF3</);
  assert.match(html, />ADO3</);
  assert.match(html, />Q9C9W9</);
  assert.match(html, /0\.789/);
  assert.match(html, /not experimentally proven direct physical binding/);
  assert.match(html, /No verified CDF3 Cytoscape export/);
  assert.equal((html.match(/<tr/g) || []).length - 1, 10);
});

test("renders a graceful empty state when STRING data is missing", async () => {
  const html = await renderStringNetwork({
    interactions: [],
    tfId: 5,
    tfName: "CDF3",
    centralAccession: "Q8LFV3",
  });

  assert.match(html, /No verified STRING interactions are recorded/);
  assert.doesNotMatch(html, /string-network-diagram/);
});

test("does not render the STRING section for another transcription factor", async () => {
  const html = await renderStringNetwork({
    interactions: verifiedCdf3Interactions,
    tfId: 6,
    tfName: "OTHER",
    centralAccession: "Q8LFV3",
  });

  assert.equal(html, "");
});