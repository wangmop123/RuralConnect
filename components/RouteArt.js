// Simple SVG picture: hospital -> 3 health posts. Stop 1 is the emergency post.
export default function RouteArt({ className = "" }) {
  return (
    <svg
      viewBox="0 0 480 320"
      className={className}
      role="img"
      aria-label="Delivery route from the district hospital to three health posts, emergency post first"
    >
      {/* hills */}
      <path d="M0 260 L70 190 L120 225 L200 130 L270 210 L340 150 L420 220 L480 180 L480 320 L0 320 Z" fill="#e3f1f4" />
      <path d="M0 290 L90 240 L170 275 L260 225 L350 280 L480 235 L480 320 L0 320 Z" fill="#cfe5ea" />

      {/* road */}
      <path
        d="M70 262 L170 170 L290 215 L400 105"
        fill="none"
        stroke="#0b4f4a"
        strokeWidth="4"
        strokeDasharray="2 10"
        strokeLinecap="round"
      />

      {/* district hospital */}
      <rect x="52" y="244" width="36" height="36" rx="6" fill="#0b4f4a" />
      <path d="M70 252v20M60 262h20" stroke="#fff" strokeWidth="5" strokeLinecap="round" />
      <text x="52" y="302" fontSize="13" fontWeight="600" fill="#10252b">District hospital</text>

      {/* stop 1: emergency (red) */}
      <circle cx="170" cy="170" r="15" fill="#c62f2f" />
      <text x="170" y="175" fontSize="14" fontWeight="700" fill="#fff" textAnchor="middle">1</text>
      <text x="170" y="144" fontSize="13" fontWeight="600" fill="#c62f2f" textAnchor="middle">Emergency</text>

      {/* stop 2 and 3: normal */}
      <circle cx="290" cy="215" r="13" fill="#0b4f4a" />
      <text x="290" y="220" fontSize="13" fontWeight="700" fill="#fff" textAnchor="middle">2</text>
      <circle cx="400" cy="105" r="13" fill="#0b4f4a" />
      <text x="400" y="110" fontSize="13" fontWeight="700" fill="#fff" textAnchor="middle">3</text>
    </svg>
  );
}