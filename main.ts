import { chmodSync, copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = resolve(process.env.MAKEFUN_OUTPUT_DIR || "/output");
mkdirSync(outDir, { recursive: true });
const header = readFileSync(source).subarray(0, 8);
const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!header.equals(pngSig)) {
  throw new Error(`entry.png is not a PNG file (bad signature: ${header.toString("hex")})`);
}
const dest = join(outDir, "entry.png");
copyFileSync(source, dest);
chmodSync(dest, 0o644);
if (statSync(dest).size !== statSync(source).size) {
  throw new Error(`entry.png copy size mismatch: ${statSync(dest).size} != ${statSync(source).size}`);
}
