// Aftermap brand mark: ThreeUI isometric triage prism with a slim, subtle modernist geometric "A"
// engraved onto the intact left face, a stepped after-state right elevation, and a scan-datum accent plane.
export function BrandMark({ size = 24 }: { size?: number }) {
  return (
    <svg
      className="brand-mark"
      width={size}
      height={size}
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
    >
      {/* Top roof plane */}
      <polygon points="16,3.5 27.5,10 16,16.5 4.5,10" fill="currentColor" />
      {/* Intact left elevation: subtle translucent plane + zero-overhang evenodd frame */}
      <polygon points="4.5,10 16,16.5 16,28.5 4.5,22" fill="currentColor" fillOpacity="0.11" />
      <path
        fillRule="evenodd"
        d="M4.5 10 L16 16.5 L16 28.5 L4.5 22 Z M5.85 12.1 L14.65 17.07 L14.65 26.38 L5.85 21.41 Z"
        fill="currentColor"
      />
      {/* Slim, subtle modernist geometric "A" (Plus Jakarta / Geist Light proportions) projected flush to left face */}
      <g transform="translate(10.25 19.35) matrix(0.8705 0.4921 0 1 0 0)">
        <path
          d="M-2.2 2.95 L-0.18 -3.1 L0.18 -3.1 L2.2 2.95 M-1.4 1.05 L1.4 1.05"
          stroke="currentColor"
          strokeOpacity="0.46"
          strokeWidth="0.72"
          strokeLinecap="butt"
          strokeLinejoin="miter"
        />
      </g>
      {/* Stepped after-state right elevation with crisp scan-datum accent plane */}
      <polygon points="16,16.5 27.5,10 27.5,16.8 16,23.3" fill="var(--hl-a, #FF6A1A)" />
      <polygon points="16,23.3 24.5,18.5 24.5,23.7 16,28.5" fill="currentColor" fillOpacity="0.46" />
      {/* Flush scan-datum seam between before/after faces */}
      <line x1="16" y1="16.5" x2="16" y2="28.5" stroke="var(--hl-a, #FF6A1A)" strokeWidth="0.95" strokeLinecap="butt" />
    </svg>
  );
}
