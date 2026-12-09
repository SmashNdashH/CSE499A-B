// What the system can't do yet, and the ideas that are planned but not built. Every number comes
// from the facts file; a fact that isn't public yet is absent, and its line is left out with it.
import { fact } from '../core/facts.ts';
import { Note, Num, Provenance } from './ResultsTables.tsx';
// Rule: any sentence about a fact that isn't public yet goes in that fact's `note`, never in this file.

export function Limitations() {
  return (
    <ul className="limits">
      <li>
        <b>Only satellite or straight-down aerial photo pairs.</b> This app reads before-and-after satellite or nadir aerial photos of the same place for rescue coordinators planning across an area; it does not read ground or phone photos of a single building.
      </li>
      <li>
        <b>Each benchmark score tests one part on its own.</b> On ten unseen test pairs the parts ran end to end as one offline chain, writing sixty reports with <Num id="report_number_check_ten" /> wrong among <Num id="report_numbers_checked_ten" /> checked numbers. On Results, however, each part is measured on its own test set and model, and Try it runs the before-and-after model in 8 bits without the 8 flipped and rotated views. <Provenance id="report_number_check_ten" />
      </li>
      <li><b>Distances and areas on this site are in pixels.</b> DisasterM3's masks carry no ground scale, so no number shown on this site is in metres yet (xBD's own label files do carry coordinates and ground scale).</li>
      {fact('generated_before_miou') && (
        <li>
          <b>Without a before photo, generated before-photos failed.</b> Two image generators trained to synthesize a before-photo from the after-photo scored <Num id="generated_before_miou" /> mIoU when fed to the before-and-after model, missing the <Num id="generated_before_bar" /> bar and falling below the after-only model (<Num id="field_unet_miou_clean" />). When no before-photo exists, the system therefore uses the after-only model directly. <Provenance id="generated_before_miou" />
        </li>
      )}
      {fact('table_counting_accuracy') && (
        <li>
          <b>Building counts are weak.</b> About a third of the benchmark's counting questions come out right (<Num id="table_counting_accuracy" />), level with the base language model (<Num id="base_counting_accuracy" />).
          <Note id="no_image_rule" /> <Provenance id="table_counting_accuracy" />
        </li>
      )}
      {fact('after_only_finder_recall') && (
        <li>
          <b>Without a before photo, rubble is hard to find.</b> On the after photo alone, SAM 3's building outlines cover only <Num id="after_only_finder_recall" /> of the destroyed-building area, because rubble doesn't look like a building. <Provenance id="after_only_finder_recall" />
        </li>
      )}
      {fact('misaligned_pairs') && (
        <li>
          <b>Many pairs don't line up.</b> In <Num id="misaligned_pairs" /> of the pairs measured, the before and after photos are shifted by more than 2 pixels, so a building's two crops can be off. <Provenance id="misaligned_pairs" />
        </li>
      )}
      {/* An 18 Nov result: its wording lives in the facts file, so it stays out of the build until then. */}
      {fact('test_turkey_destroyed_iou') && (
        <li><Note id="test_turkey_destroyed_iou" /> <Provenance id="test_turkey_destroyed_iou" /></li>
      )}
      <li><b>The reports' quality hasn't been judged,</b> and they contain known errors, such as a made-up hotline number. They are shown word for word, with the errors marked.</li>
      <li>
        <b>Language models are slow on a laptop processor and not yet measured on a phone.</b> On a laptop processor with no graphics card and the internet off, our 4-bit 3B answers in <Num id="laptop_3b_seconds" /> per question and the 4-bit 7B report chain writes six reports in <Num id="laptop_report_minutes_wildfire" /> to <Num id="laptop_report_minutes_quake" /> per pair. <Provenance id="laptop_3b_seconds" /> <Provenance id="laptop_report_minutes_wildfire" />
      </li>
      <li><b>A building the model misses is never counted.</b> And every class, count and hot spot here is a model's estimate.</li>
    </ul>
  );
}

const IDEAS: [string, string][] = [
  ['Real 3D reconstruction', 'A 3D model of one disaster site from drone video taken from several angles. Our satellite pairs show each place from one angle only, so it would stand apart from this pipeline. The 3D view on this site is our 2D results raised into blocks, not a reconstruction.'],
  ['Where shaking was strongest', 'For one earthquake, fitting how damage falls off with distance to estimate the shaking, then checking it against the official shake map. It needs each image placed on a map.'],
  ['Advice on ground sensors', "Our first plan (CSE499A) was to suggest where rescuers should place listening devices or radar. Our data has no information about a building's structure or the spaces inside the rubble, so nothing on this site gives such advice."],
  ['Thermal imagery', 'Our images are ordinary colour photos, with no thermal channel, so the system cannot see heat.'],
  ['Cleared access routes', 'Routing rescue teams along roads that are still open would need the road network and the images placed on a map. Not built.'],
];

export function FutureIdeas() {
  return (
    <>
      <p className="limits-note">Nothing below is built. Each is described only in words, so it can't be mistaken for a result.</p>
      <dl className="ideas">
        {/* Wording about the 3B lives in the facts file, so it stays out of the build until it's public. */}
        {fact('vl3b_peak_memory') && <div><dt>A smaller report writer</dt><dd><Note id="vl3b_peak_memory" /> <Provenance id="vl3b_peak_memory" /></dd></div>}
        {IDEAS.map(([t, d]) => <div key={t}><dt>{t}</dt><dd>{d}</dd></div>)}
      </dl>
    </>
  );
}
