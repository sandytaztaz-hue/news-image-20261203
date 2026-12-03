// Copy the verified entry image to the grader output directory.
//
// Standard library only: reads entry.png from this file's own directory,
// checks the PNG signature, copies it to MAKEFUN_OUTPUT_DIR
// (default /output), makes the copy readable, and throws if the copied
// size differs from the source size.
import { copyFileSync, chmodSync, readFileSync, statSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const dir = dirname(fileURLToPath(import.meta.url));
const source = join(dir, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const target = join(outDir, "entry.png");

const head = readFileSync(source).subarray(0, 8);
const pngSignature = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
if (!head.equals(pngSignature)) {
  throw new Error("entry.png does not start with the PNG signature");
}

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
chmodSync(target, 0o644);

const sourceSize = statSync(source).size;
const targetSize = statSync(target).size;
if (targetSize !== sourceSize) {
  throw new Error(
    `copied size ${targetSize} differs from source size ${sourceSize}`
  );
}
console.log(`copied entry.png (${sourceSize} bytes) to ${target}`);
