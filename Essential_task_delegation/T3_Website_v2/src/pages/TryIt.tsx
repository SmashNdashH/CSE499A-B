// Try it: the 8-bit before-and-after model, run on the visitor's own photos inside their browser.
import { TryItRunner } from '../components/TryItRunner.tsx';

export default function TryIt() {
  return (
    <section className="a-section a-page" aria-labelledby="try-h1">
      <header className="p3-intro p3-glass">
        <h1 id="try-h1">Run the model on your own photos</h1>
        <p className="a-lede">Choose two satellite photos of the same place, one taken before a disaster and one after, or only the after-photo if there is no before-photo. The model runs inside your browser, so the photos never leave your device.</p>
        <p className="ws-note">This app reads satellite photos, or aerial photos taken straight down, as a before-and-after pair of the same place. It is built for rescue coordinators planning across an area, and does not read ground or phone photos of a single building.</p>
      </header>
      <TryItRunner />
    </section>
  );
}
