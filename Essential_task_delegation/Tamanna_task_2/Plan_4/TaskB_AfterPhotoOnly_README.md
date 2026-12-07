# Task B: the after-photo-only mode on "Try it" (done 7 Dec 2026)

Built by Abrar for Tamanna's Plan 4 ([brief, section 3](Plan_4_Brief.md)), in both prototypes of the website: [T3_Website](../../T3_Website/) and [T3_Website_v2](../../T3_Website_v2/).

![Try it with the switch on: the after-photo-only model's map of the Moore tornado gallery photo](results/TaskB/try_after_only_moore.png)

## What it does

- **A switch on Try it: "I have only an after-photo".** When it's on, the page asks for one photo and runs R9 (our U-Net that reads only the after-photo) in 8 bits, `/model/r9_int8_static_keep1_3.onnx`, instead of R11 (the before-and-after U-Net).
- **The result is labelled** "After-photo-only model, 8-bit" (it said "(R9)" until 7 Dec, when the site dropped run codes), in the layers panel and in "Where this map comes from" (which names the file and links L1b's README).
- **"What runs here" says why it's the fallback:** without a before-photo the map finds fewer buildings. On the 605 clean validation pairs R9 scores mIoU 0.540 (the overlap between predicted and true pixels, averaged over the four classes) against 0.581 for R11, both at full precision with 8 flipped and rotated views. The two numbers are the site's facts `field_unet_miou_clean` and `pair_unet_miou_clean`, each linked to its source on the page.
- **The exact-size check stays:** a model file of any size other than 33,125,992 bytes is refused, by the page and by the installed app's stored copy.

## What changed (the same in both prototypes)

| File | Change |
|---|---|
| `src/core/modelConfig.ts` | `AFTER_ONLY_MODEL` beside `FIELD_MODEL`: R9's file, size, notebook and `images: ['after']`. R11's config is unchanged. R9's input and output names (`image`, `logits`) were checked with ONNX Runtime first. |
| `src/core/segment.worker.ts` | Runs the model each request names. One model stays in memory at a time: switching releases the other first. |
| `src/components/TryItRunner.tsx` | The switch, and every use of the model's file, size and photos read from the chosen config. |
| `public/sw.js` | The installed app's size check covers both model files (it covered only R11's). |
| `package.json` (`check:model-file`) | A deploy needs both model files at their exact sizes. |
| `scripts/check-browser-model.ts` | `MODEL=after` runs the browser check with the switch on. Its results get their own file names. |
| `src/core/useGallery.ts`, `src/pages/TryIt.tsx`, `src/components/SplineLayersPanel.tsx`, `src/site/site.css` | The label, the page's opening line ("or only the after-photo"), "R9" kept capitalised in the layers panel, and the switch's spacing (a 44 px tap target). |

## Checks (7 Dec, this PC, headless Chrome, 20 threads)

| Check | Rule (the brief's) | Prototype 2 | Prototype 1 |
|---|---|---|---|
| Switch on, October's test image (`hurricane-harvey_00000099_post_disaster.png`) | the same class as the native run (ONNX Runtime Node) on at least 99.9% of pixels | **100%** (0 of 1,048,576 differ); the native class counts equal October's native run of the same file | **100%** |
| Switch on, Moore tornado 120 (gallery photo) | the same | **99.9858%** (149 differ) | **99.9858%** |
| Switch on, Santa Rosa wildfire 58 (gallery photo) | the same | 99.8144% (1,946 differ): under the rule | not run |
| Switch off (R11), Moore tornado 120 | the same | **99.9882%** (124 differ, as on 18 Nov) | **99.9882%** |
| Switch off (R11), Santa Rosa wildfire 58 | the same | 99.8448% (1,627 differ, as on 18 Nov): under the rule | not run |
| `npm run deploy:check` | passes | passes | passes |
| Requests leaving 127.0.0.1 during a run | none | none | none |
| Offline in the installed app: load Try it once, cut the network, reload, switch on, run | R9 runs | runs, from the stored copy | runs, from the stored copy |

- **Santa Rosa is under the rule for both models, and was before this change.** R11 differs on the same 1,627 pixels as on 18 Nov. The cause recorded then (in the site's README) holds for R9 too: ONNX Runtime's WebAssembly and its native code do 8-bit arithmetic very slightly differently, which flips pixels that sit right on a class boundary, and Santa Rosa's dense rows of houses have many of those. The photo's decoding isn't the cause: on 18 Nov a lossless PNG gave the same pixels as the WebP.
- **The model's accuracy** was measured natively in L1b ([README](../../Champion_Task/L1B-results/L1b/README.md)). The browser check only shows that the browser gives the native map.

## How to repeat

In either prototype: `npm run build`, then `npm run preview` (leave it running). In a second terminal, in PowerShell:
- switch on: `$env:MODEL = "after"; npm run check:model`
- switch off: `Remove-Item Env:MODEL; npm run check:model`

`$env:IMAGE` (the after-photo) and `$env:BEFORE` choose other photos; with the switch on, the default is October's test image from xBD's `train/images`.
