import { fmtPct } from "@/lib/format";

type Peer = { ticker: string; company: string; side: string; revenuePerEmployeeK: number; grossMargin: number; coreOpMargin: number };
type Medians = Record<string, Record<string, number | null>>;

const METRICS = [
  { key: "grossMargin", label: "Gross margin", min: 0.3, max: 0.8, fmt: (v: number) => fmtPct(v) },
  { key: "coreOpMargin", label: "Core operating margin", min: -0.12, max: 0.24, fmt: (v: number) => fmtPct(v) },
  { key: "revenuePerEmployeeK", label: "Revenue per employee", min: 100, max: 600, fmt: (v: number) => `$${Math.round(v)}K` },
] as const;

/** Strip plots: each peer is a dot, the median is the tick the P&L uses. Two rows per metric (platform peers, add-on peers). */
export default function PeerStrips({ peers, medians, names }: { peers: Peer[]; medians: Medians; names: { platform: string; addon: string } }) {
  const W = 560, left = 20, right = 20, panelH = 128;
  const rows = [
    { side: "platform", color: "var(--series-1)", label: `Peers for ${names.platform}` },
    { side: "addon", color: "var(--series-2)", label: `Peers for ${names.addon}` },
  ];
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${METRICS.length * panelH}`} role="img" aria-label="Peer companies by metric, with medians">
        {METRICS.map((m, mi) => {
          const x = (v: number) => left + ((v - m.min) / (m.max - m.min)) * (W - left - right);
          const y0 = mi * panelH;
          return (
            <g key={m.key}>
              <text x={0} y={y0 + 14} className="label" fontWeight={600}>{m.label}</text>
              {m.key === "coreOpMargin" && <line x1={x(0)} x2={x(0)} y1={y0 + 34} y2={y0 + 112} className="axis" />}
              {rows.map((r, ri) => {
                const y = y0 + 52 + ri * 38;
                const med = medians[r.side][m.key] as number;
                return (
                  <g key={r.side}>
                    <line x1={left} x2={W - right} y1={y} y2={y} className="grid" />
                    {peers.filter((p) => p.side === r.side).map((p) => (
                      <circle key={p.ticker} className="fade" cx={x(Math.min(m.max, Math.max(m.min, p[m.key])))} cy={y} r={5}
                        fill={r.color} fillOpacity={0.55} stroke="#fff" strokeWidth={2}>
                        <title>{`${p.company} (${p.ticker}): ${m.fmt(p[m.key])}`}</title>
                      </circle>
                    ))}
                    <line x1={x(med)} x2={x(med)} y1={y - 11} y2={y + 11} stroke="var(--ink)" strokeWidth={2} />
                    <text x={x(med)} y={y - 14} textAnchor="middle" className="value" fontSize={12}>{`median ${m.fmt(med)}`}</text>
                  </g>
                );
              })}
            </g>
          );
        })}
      </svg>
      <div className="legend">
        {rows.map((r) => <span key={r.side}><i style={{ background: r.color }} />{r.label}</span>)}
        <span><i style={{ background: "var(--ink)", borderRadius: 0, width: 2 }} />Median used in the P&L</span>
      </div>
    </div>
  );
}
