import { fmtInt } from "@/lib/format";

type Layer = { layer: number; name: string; positions: number; medianSpan: number | null; minSpan: number | null; maxSpan: number | null };

/** The org chart as a pyramid: names on the left, one centered bar per layer (width = positions), median span on the right.
 *  The layer the story is about is the only colored one. */
export default function Layers({ layers, focus }: { layers: Layer[]; focus: number }) {
  const W = 560, rowH = 48, barH = 24, labelW = 190, spanW = 92;
  const mid = labelW + (W - labelW - spanW) / 2, half = (W - labelW - spanW) / 2 - 8;
  const max = Math.max(...layers.map((l) => l.positions));
  const w = (v: number) => Math.max(6, Math.sqrt(v / max) * half * 2); // square-root scale keeps the top layers visible
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${layers.length * rowH + 28}`} role="img" aria-label="Positions by layer, with median span of control">
        <text x={0} y={14} className="label-muted">Layer</text>
        <text x={mid} y={14} textAnchor="middle" className="label-muted">Positions</text>
        <text x={W} y={14} textAnchor="end" className="label-muted">Median span</text>
        {layers.map((l, i) => {
          const y = 26 + i * rowH;
          const bw = w(l.positions);
          const isFocus = l.layer === focus;
          return (
            <g key={l.layer}>
              <title>{`Layer ${l.layer}, ${l.name}: ${fmtInt(l.positions)} positions${l.medianSpan ? `, median span ${l.medianSpan}` : ""}`}</title>
              <text x={0} y={y + 17} className={isFocus ? "value" : "label"}>{l.name}</text>
              <rect className="grow-y" style={{ transitionDelay: `${i * 120}ms` }} x={mid - bw / 2} y={y} width={bw} height={barH} rx={4}
                fill={isFocus ? "var(--series-2)" : "var(--series-1)"} />
              <text x={mid} y={y + 17} textAnchor="middle" fontSize={12} fontWeight={600}
                fill={bw > 44 ? "#ffffff" : "var(--ink)"} dx={bw > 44 ? 0 : bw / 2 + 18}>{fmtInt(l.positions)}</text>
              <text x={W} y={y + 17} textAnchor="end" className={isFocus ? "value" : "label"}>
                {l.medianSpan === null ? "none" : `${l.medianSpan}`}
              </text>
            </g>
          );
        })}
      </svg>
      <p className="viz-sub" style={{ marginTop: "0.5rem" }}>
        Bar width uses a square-root scale so the CEO and the nine function heads stay visible next to 1,028 individual contributors.
      </p>
    </div>
  );
}
