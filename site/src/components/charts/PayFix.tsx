import { fmtK, fmtInt } from "@/lib/format";

type Level = { level: string; headcount: number; samplePay: number; marketPay: number };

/** Dumbbell: the sample's own pay (inflated to 2025) vs the market pay used in the model, median by level. */
export default function PayFix({ levels }: { levels: Level[] }) {
  const W = 560, left = 150, right = 30, rowH = 56, top = 34;
  const max = 1_000_000;
  const x = (v: number) => left + (v / max) * (W - left - right);
  const ticks = [0, 250_000, 500_000, 750_000, 1_000_000];
  const H = top + levels.length * rowH + 10;
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Median pay by level: sample pay versus market pay">
        {ticks.map((t) => (
          <g key={t}>
            <line x1={x(t)} x2={x(t)} y1={top - 8} y2={H - 6} className="grid" />
            <text x={x(t)} y={top - 14} textAnchor="middle" className="label-muted">{t === 0 ? "$0" : t === 1_000_000 ? "$1M" : `$${t / 1000}K`}</text>
          </g>
        ))}
        {levels.map((l, i) => {
          const y = top + i * rowH + 24;
          const out = l.samplePay / l.marketPay > 2;
          return (
            <g key={l.level}>
              <title>{`${l.level} (${fmtInt(l.headcount)}): sample ${fmtK(l.samplePay)}, market ${fmtK(l.marketPay)}`}</title>
              <text x={0} y={y + 4} className="label">{l.level}</text>
              <text x={0} y={y + 20} className="label-muted">{`${fmtInt(l.headcount)} people`}</text>
              <line className="fade" x1={x(l.marketPay)} x2={x(l.samplePay)} y1={y} y2={y}
                stroke={out ? "var(--series-2)" : "var(--neutral-mark)"} strokeWidth={2} />
              <circle className="fade" cx={x(l.samplePay)} cy={y} r={6} fill={out ? "var(--series-2)" : "var(--neutral-mark)"} stroke="#fff" strokeWidth={2} />
              <circle cx={x(l.marketPay)} cy={y} r={6} fill="var(--series-1)" stroke="#fff" strokeWidth={2} />
              {out && <text className="value fade" x={x(l.samplePay) + 10} y={y - 8}>{fmtK(l.samplePay)}</text>}
            </g>
          );
        })}
      </svg>
      <div className="legend">
        <span><i style={{ background: "var(--series-1)" }} />Market pay used in the model (BLS, May 2025)</span>
        <span><i style={{ background: "var(--neutral-mark)" }} />Sample's own pay, inflated to 2025</span>
        <span><i style={{ background: "var(--series-2)" }} />More than 2x the market</span>
      </div>
      <details className="numbers">
        <summary>See the numbers</summary>
        <table>
          <thead><tr><th>Level</th><th className="r">People</th><th className="r">Sample pay</th><th className="r">Market pay</th></tr></thead>
          <tbody>{levels.map((l) => (
            <tr key={l.level}><td>{l.level}</td><td className="r">{fmtInt(l.headcount)}</td><td className="r">{fmtK(l.samplePay)}</td><td className="r">{fmtK(l.marketPay)}</td></tr>
          ))}</tbody>
        </table>
      </details>
    </div>
  );
}
