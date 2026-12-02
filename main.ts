// Cutest Kitten Picture Showdown — entry program.
//
// The judged artifact is entry.png, an original kitten illustration drawn
// programmatically with PIL (see render_candidates.py) and picked as the
// winner of a 3-candidate tournament against the kit's judge criteria.
// This program only copies that image to /output/entry.png, byte-for-byte.
// Node 22 stdlib only; no network access; fully deterministic.
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
// The gate reads /output/entry.png (absolute, per competition.yaml).
const outDir = "/output";
const dest = join(outDir, "entry.png");

if (!existsSync(source)) {
  throw new Error(`entry.png not found next to main.ts: ${source}`);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(source, dest);
const bytes = statSync(dest).size;
if (bytes > 1_048_576) {
  throw new Error(`entry.png too large for the gate: ${bytes} bytes`);
}
console.log(`wrote ${dest} (${bytes} bytes)`);
