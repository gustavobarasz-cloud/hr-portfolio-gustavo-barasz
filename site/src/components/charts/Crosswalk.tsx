import { fmtInt, fmtPct } from "@/lib/format";

type Example = { job: string; positions: number; code: string };

const confColor: Record<string, string> = { high: "#1757ac", medium: "#519ced", low: "#b6d5f8" };
const confInk: Record<string, string> = { high: "#ffffff", medium: "#0b0b0b", low: "#0b0b0b" };

/** One tall segmented bar (positions by mapping confidence), then sample mappings. */
export default function Crosswalk({ confidence, examples }: { confidence: Record<string, number>; examples: Example[] }) {
  const total = Object.values(confidence).reduce((a, b) => a + b, 0);
  const W = 560, H = 28;
  let x = 0;
  const order = ["high", "medium", "low"];
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Positions by crosswalk confidence">
        {order.map((k) => {
          const w = (confidence[k] / total) * W;
          const seg = (
            <g key={k} className="fade">
              <title>{`${k} confidence: ${fmtInt(confidence[k])} positions (${fmtPct(confidence[k] / total)})`}</title>
              <rect x={x} y={0} width={Math.max(0, w - 2)} height={H} rx={4} fill={confColor[k]} />
              {w > 60 && <text x={x + 8} y={18} fontSize={12} fontWeight={600} fill={confInk[k]}>{fmtPct(confidence[k] / total)}</text>}
            </g>
          );
          x += w;
          return seg;
        })}
      </svg>
      <div className="legend">
        {order.map((k) => (
          <span key={k}><i style={{ background: confColor[k] }} />{`${k[0].toUpperCase()}${k.slice(1)} confidence · ${fmtInt(confidence[k])}`}</span>
        ))}
      </div>
      <table className="num" style={{ width: "100%", borderCollapse: "collapse", marginTop: "1.25rem", fontSize: "0.85rem" }}>
        <thead>
          <tr style={{ textAlign: "left", color: "var(--slate)" }}>
            <th style={{ padding: "0.3rem 0" }}>Company title</th><th>Government code</th><th style={{ textAlign: "right" }}>Positions</th>
          </tr>
        </thead>
        <tbody>
          {examples.map((e) => (
            <tr key={e.job} style={{ borderTop: "1px solid var(--rule)" }}>
              <td style={{ padding: "0.4rem 0" }}>{e.job}</td>
              <td>{e.code}</td>
              <td style={{ textAlign: "right" }}>{fmtInt(e.positions)}</td>
            </tr>
          ))}
        </tbody>
      </table>
      <p className="viz-sub" style={{ marginTop: "0.5rem" }}>The eight largest titles. Leaders and analysts take a different code in each function, so a Finance analyst and a Marketing analyst are priced and skilled differently.</p>
    </div>
  );
}
