// Entry point: writes the finished picture to the output directory.
//
// The artwork itself is drawn by make-image.py (an original flat
// illustration rendered with Pillow) and committed beside this file as
// entry.png, so a run is a deterministic copy of exactly those bytes:
// a 1024x1024 PNG, well under the 1 MiB gate.
import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";

// Self-check against the gate before writing anything: a whole PNG,
// exactly 1024x1024 (IHDR width/height), at most 1 MiB.
const head = readFileSync(src).subarray(0, 24);
const isPng =
  head.length === 24 &&
  head.subarray(0, 8).equals(
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
  ) &&
  head.toString("ascii", 12, 16) === "IHDR";
const width = isPng ? head.readUInt32BE(16) : 0;
const height = isPng ? head.readUInt32BE(20) : 0;
const bytes = statSync(src).size;
if (!isPng || width !== 1024 || height !== 1024 || bytes > 1024 * 1024) {
  throw new Error(
    `entry.png fails the gate: png=${isPng} ${width}x${height} ${bytes} bytes`,
  );
}

mkdirSync(outDir, { recursive: true });
copyFileSync(src, join(outDir, "entry.png"));
console.log(`wrote ${join(outDir, "entry.png")} (${width}x${height}, ${bytes} bytes)`);
