// The one place that says what the in-browser model reads. The page, the worker and the parity
// check all take it from here.
//
// Since 18 Nov this is the before-and-after model in 8 bits (L1c: R11, `r11_int8_static_keep1_3.onnx`).
// It reads both photos as 6 channels in R11's order, the after-photo first, as it was trained; the page
// asks for two photos and the worker stacks them in that order. Checked with onnx: input `image`
// [1, 6, 1024, 1024], output `logits` [1, 4, 1024, 1024]. The after-photo model it replaced (L1b: R9,
// `r9_int8_static_keep1_3.onnx`, 33,125,992 bytes, `images: ['after']`) works the same way with one photo.
export const FIELD_MODEL = {
  /** Shown wherever the result is labelled. */
  label: 'Before-and-after model, 8-bit',
  file: '/model/r11_int8_static_keep1_3.onnx',
  /** Exact size of the file; a download of any other size is refused. */
  bytes: 33_163_619,
  inputName: 'image',
  outputName: 'logits',
  /** The model reads a square of this many pixels a side. */
  size: 1024,
  /** Which photos the model reads, in channel order: 3 channels (red, green, blue) each. */
  images: ['after', 'before'] as ('before' | 'after')[],
  /** Each channel: (value - mean x 255) / (std x 255), on 0 to 255 values. The ImageNet constants. */
  mean: [0.485, 0.456, 0.406],
  std: [0.229, 0.224, 0.225],
  /** Output channels: background, intact, damaged, destroyed. */
  classes: 4,
  /** Where the export and its measurements are recorded. */
  notebook: 'Essential_task_delegation/Champion_Task/L1C-results/L1c/README.md',
};

export type ModelConfig = typeof FIELD_MODEL;

/**
 * Try it's "I have only an after-photo" switch (Plan 4, Task B): the after-photo model in 8 bits
 * (L1b: R9), for a disaster with no before-photo. Same input and output names as R11 (checked with
 * onnxruntime-node: `image`, `logits`), one photo, so 3 input channels.
 */
export const AFTER_ONLY_MODEL: ModelConfig = {
  ...FIELD_MODEL,
  label: 'After-photo-only model, 8-bit',
  file: '/model/r9_int8_static_keep1_3.onnx',
  bytes: 33_125_992,
  images: ['after'],
  notebook: 'Essential_task_delegation/Champion_Task/L1B-results/L1b/README.md',
};

/** Where the runtime's own WebAssembly files are served from (our origin, never a CDN). */
export const RUNTIME_PATH = '/ort/';

/**
 * RGBA pixels (one size x size picture per entry of `images`) to the model's input:
 * channels first, float32, normalised. The same arithmetic as the browser test kit's prep.py,
 * rounded to 32-bit floats at each step as numpy does there. Without that rounding the input
 * differs in its last bit, and on the test image the 8-bit model's class counts moved by 25 pixels.
 */
export function toInput(pictures: Uint8ClampedArray[], size = FIELD_MODEL.size): Float32Array {
  const f = Math.fround;
  const n = size * size;
  const out = new Float32Array(pictures.length * 3 * n);
  pictures.forEach((rgba, p) => {
    for (let c = 0; c < 3; c++) {
      const mean = f(f(FIELD_MODEL.mean[c]) * 255), std = f(f(FIELD_MODEL.std[c]) * 255);
      const at = (p * 3 + c) * n;
      for (let i = 0; i < n; i++) out[at + i] = f(rgba[i * 4 + c] - mean) / std;
    }
  });
  return out;
}

/** The class with the highest score at each pixel; the lower class id wins a tie, as in the test kit. */
export function toMask(logits: Float32Array, n: number, classes = FIELD_MODEL.classes): Uint8Array {
  const mask = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    let best = 0, v = logits[i];
    for (let k = 1; k < classes; k++) { const u = logits[k * n + i]; if (u > v) { v = u; best = k; } }
    mask[i] = best;
  }
  return mask;
}
