// Simple original silhouettes, drawn in SVG so no image files are needed.
const heights = [30,52,40,70,46,88,60,104,72,50,92,64,80,42,58,36]

export function Skyline({ className }) {
  return (
    <svg viewBox="0 0 320 110" preserveAspectRatio="xMaxYMax slice" className={className} aria-hidden="true">
      {heights.map((h, i) => <rect key={i} x={i * 20} y={110 - h} width="17" height={h} fill="currentColor" />)}
    </svg>
  )
}

export function Pylon({ className }) {
  return (
    <svg viewBox="0 0 100 120" className={className} fill="none" stroke="currentColor" strokeWidth="1.5" aria-hidden="true">
      <path d="M30 120 L46 10 H54 L70 120 M25 30 H75 M20 50 H80 M43 30 L58 50 L38 78 L66 100 L30 120 M57 30 L42 50 L62 78 L34 100 L70 120" />
    </svg>
  )
}
