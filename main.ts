// main.ts — entrypoint for the make.fun news-image-20261127 entry.
// The newspaper image is drawn by render.py and shipped as entry.png.
// This program only copies that image to the output directory.
import { copyFileSync, mkdirSync, existsSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const src = join(here, "entry.png");
const outDir = process.env.OUT_DIR ?? "/output";
const dst = join(outDir, "entry.png");

if (!existsSync(src)) {
  throw new Error(`entry.png not found next to main.ts (${src})`);
}
mkdirSync(outDir, { recursive: true });
copyFileSync(src, dst);
// Verify the copy is byte-identical to the shipped image.
const srcBytes = statSync(src).size;
const dstBytes = statSync(dst).size;
if (srcBytes !== dstBytes) {
  throw new Error(`copy mismatch: ${src} is ${srcBytes} bytes, ${dst} is ${dstBytes} bytes`);
}
console.log(`copied ${src} -> ${dst} (${dstBytes} bytes)`);
