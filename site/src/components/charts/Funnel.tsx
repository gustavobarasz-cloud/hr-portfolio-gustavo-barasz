import { fmtInt } from "@/lib/format";

type Row = { label: string; value: number; aside?: string };

/** Horizontal bars, one per stage of the data path. Single series, so no legend: the title names it. */
export default function Funnel({ rows }: { rows: Row[] }) {
  const W = 560, rowH = 78, barH = 22, left = 0, max = Math.max(...rows.map((r) => r.value));
  const scale = (v: number) => (v / max) * (W - 70);
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${rows.length * rowH}`} role="img" aria-label="Data funnel from source positions to priced positions">
        {rows.map((r, i) => {
          const y = i * rowH;
          return (
            <g key={r.label}>
              <title>{`${r.label}: ${fmtInt(r.value)}`}</title>
              <text x={left} y={y + 14} className="label">{r.label}</text>
              <path
                className="grow"
                style={{ transitionDelay: `${i * 140}ms` }}
                d={roundedRight(left, y + 22, scale(r.value), barH, 4)}
                fill="var(--series-1)"
              />
              <text x={left + scale(r.value) + 8} y={y + 22 + barH / 2 + 5} className="value fade">{fmtInt(r.value)}</text>
              {r.aside && <text x={left} y={y + 22 + barH + 15} className="label-muted">{r.aside}</text>}
            </g>
          );
        })}
      </svg>
    </div>
  );
}

/** Bar with a 4px rounded data end and a square baseline end. */
export function roundedRight(x: number, y: number, w: number, h: number, r: number) {
  const rr = Math.min(r, w / 2, h / 2);
  return `M${x},${y} H${x + w - rr} Q${x + w},${y} ${x + w},${y + rr} V${y + h - rr} Q${x + w},${y + h} ${x + w - rr},${y + h} H${x} Z`;
}
