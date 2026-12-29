import assert from "node:assert/strict";
import test from "node:test";

import config from "../vite.config.js";

test("Vite keeps the local API proxy on the frontend origin", () => {
  assert.equal(config.server.host, "127.0.0.1");
  assert.equal(config.server.port, 4173);
  assert.equal(config.server.strictPort, true);
  assert.deepEqual(config.server.proxy["/api"], {
    target: "http://127.0.0.1:8000",
    changeOrigin: true,
  });
});
