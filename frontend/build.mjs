// Build the card into the integration, with the version of the manifest.
import { readFileSync } from "node:fs";
import { build } from "esbuild";

const manifest = JSON.parse(
  readFileSync(new URL("../custom_components/haarr/manifest.json", import.meta.url), "utf8"),
);

await build({
  entryPoints: ["src/haarr-card.ts"],
  bundle: true,
  format: "esm",
  target: "es2022",
  minify: true,
  legalComments: "eof",
  define: { __HAARR_VERSION__: JSON.stringify(manifest.version) },
  outfile: "../custom_components/haarr/frontend/haarr-card.js",
});
