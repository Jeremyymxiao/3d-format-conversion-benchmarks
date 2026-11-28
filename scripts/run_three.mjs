import { readFile, writeFile } from 'node:fs/promises';
import { DOMParser } from 'linkedom';
import { STLExporter } from 'three/addons/exporters/STLExporter.js';
import { ThreeMFLoader } from 'three/addons/loaders/3MFLoader.js';

const [source, output] = process.argv.slice(2);
if (!source || !output) {
  throw new Error('Usage: node scripts/run_three.mjs input.3mf output.stl');
}

globalThis.DOMParser = DOMParser;
const bytes = await readFile(source);
const data = bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
const scene = new ThreeMFLoader().parse(data);
scene.updateMatrixWorld(true);
await writeFile(output, new Uint8Array(new STLExporter().parse(scene, { binary: true }).buffer));
