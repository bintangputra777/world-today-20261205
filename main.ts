// world-today-20261205 — entrypoint for make.fun bounty news-image-20261205.
// scripts/render.py pre-renders the 5 December 2026 front page into
// assets/entry.png. This entrypoint copies that PNG into the output
// directory and verifies the copy with SHA-256. No network, no drawing.

import { copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024; // platform cap: at most 1 MiB
const MAX_DIMENSION = 1024; // platform cap: at most 1024x1024 pixels
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "assets", "entry.png");
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const outputPath = join(outputDir, "entry.png");

function sha256Hex(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}

function checkPngHeader(bytes) {
  if (bytes.length < 24) {
    throw new Error(
      `assets/entry.png is only ${bytes.length} bytes, too short for a PNG header`,
    );
  }
  for (let i = 0; i < PNG_SIGNATURE.length; i++) {
    if (bytes[i] !== PNG_SIGNATURE[i]) {
      throw new Error("assets/entry.png does not start with the PNG signature");
    }
  }
  const width = bytes.readUInt32BE(16);
  const height = bytes.readUInt32BE(20);
  if (width > MAX_DIMENSION || height > MAX_DIMENSION) {
    throw new Error(
      `assets/entry.png is ${width}x${height}, over the ${MAX_DIMENSION}x${MAX_DIMENSION} limit`,
    );
  }
  return { width, height };
}

function main() {
  const sourceSize = statSync(sourcePath).size;
  if (sourceSize > MAX_BYTES) {
    throw new Error(
      `assets/entry.png is ${sourceSize} bytes, over the 1 MiB cap (${MAX_BYTES})`,
    );
  }
  const sourceBytes = readFileSync(sourcePath);
  const { width, height } = checkPngHeader(sourceBytes);

  mkdirSync(outputDir, { recursive: true });
  copyFileSync(sourcePath, outputPath);

  const copiedBytes = readFileSync(outputPath);
  const sourceHash = sha256Hex(sourceBytes);
  const copiedHash = sha256Hex(copiedBytes);
  if (copiedHash !== sourceHash) {
    throw new Error(
      `SHA-256 mismatch after copy: source ${sourceHash}, output ${copiedHash}`,
    );
  }

  console.log(`entry.png ${copiedBytes.length} bytes ${width}x${height} sha256 ${copiedHash}`);
  console.log(`wrote ${outputPath}`);
}

main();
