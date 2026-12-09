// Peak memory of the four ONNX U-Nets on one 1024 x 1024 input, 4 threads, each in a fresh process.
//   node measure_peak_memory.mjs            (runs all four, writes peak_memory.csv)
// The runtime is onnxruntime-node 1.20.1 from the website's node_modules (the same runtime family as the
// browser's ONNX Runtime Web). Peak = the process's maximum resident set (working set on Windows), from
// process.resourceUsage().maxRSS, after loading the model and running it twice.
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const CT = path.resolve(HERE, '..');
const MODELS = [
  ['After-only U-Net, ONNX FP32', path.join(CT, 'L1-results/L1/r9_fp32.onnx'), 3],
  ['After-only U-Net, ONNX INT8 (keep 1+3)', path.join(CT, 'L1B-results/L1b/r9_int8_static_keep1_3.onnx'), 3],
  ['Before-and-after U-Net, ONNX FP32', path.join(CT, 'L1C-results/L1c/r11_fp32.onnx'), 6],
  ['Before-and-after U-Net, ONNX INT8 (keep 1+3)', path.join(CT, 'L1C-results/L1c/r11_int8_static_keep1_3.onnx'), 6],
];

if (process.argv[2] === 'one') {
  const [, , , file, ch] = process.argv;
  const require = createRequire(path.resolve(CT, '../T3_Website_v2/package.json'));
  const ort = require('onnxruntime-node');
  const base = process.memoryUsage().rss;
  const s = await ort.InferenceSession.create(file, { intraOpNumThreads: 4, interOpNumThreads: 1 });
  const x = new ort.Tensor('float32', new Float32Array(+ch * 1024 * 1024).fill(0.5), [1, +ch, 1024, 1024]);
  for (let i = 0; i < 2; i++) await s.run({ [s.inputNames[0]]: x });
  console.log(JSON.stringify({ base_mb: base / 2 ** 20, peak_mb: process.resourceUsage().maxRSS / 1024 }));
} else {
  const rows = ['variant,file,file_bytes,process_base_mb,peak_working_set_mb'];
  for (const [name, file, ch] of MODELS) {
    const r = JSON.parse(execFileSync(process.execPath, [fileURLToPath(import.meta.url), 'one', file, String(ch)], { encoding: 'utf8' }).trim().split('\n').pop());
    rows.push(`"${name}",${path.relative(CT, file).replaceAll('\\', '/')},${fs.statSync(file).size},${r.base_mb.toFixed(0)},${r.peak_mb.toFixed(0)}`);
    console.log(rows.at(-1));
  }
  fs.writeFileSync(path.join(HERE, 'peak_memory.csv'), rows.join('\n') + '\n');
}
