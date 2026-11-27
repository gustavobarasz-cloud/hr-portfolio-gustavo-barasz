import { fmtM, fmtPct } from "@/lib/format";
import { roundedRight } from "./Funnel";

type Scenario = { id: string; name: string; byLever: Record<string, number>; runRate: number; pctTarget: number };

/**
 * Run-rate savings per scenario, stacked in two parts: add-on levers (orange) and the platform's layer fix (blue),
 * against the synergy target (dashed line). Same colors as the rest of the site: blue = platform, orange = add-on.
 */
export default function ScenarioBars({ scenarios, target, recommended }: { scenarios: Scenario[]; target: number; recommended: string }) {
  const W = 560, rowH = 74, barH = 26, labelW = 30, top = 36;
  const max = Math.max(target, ...scenarios.map((s) => s.runRate)) * 1.08;
  const x = (v: number) => labelW + (v / max) * (W - labelW - 110);
  const H = top + scenarios.length * rowH;
  const ticks = [0, 5, 10, 15, 20, 25].filter((t) => t <= max);
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${H + 18}`} role="img" aria-label={`Run-rate savings by scenario against the ${fmtM(target)} target`}>
        {ticks.map((t) => (
          <g key={t}>
            <line x1={x(t)} x2={x(t)} y1={top - 6} y2={H} className="grid" />
            <text x={x(t)} y={H + 15} className="label-muted" textAnchor="middle">{`$${t}M`}</text>
          </g>
        ))}
        <line x1={x(target)} x2={x(target)} y1={top - 14} y2={H} stroke="var(--ink)" strokeWidth={1.5} strokeDasharray="4 3" />
        {scenarios.map((s, i) => {
          const y = top + i * rowH + 8;
          const plat = s.byLever["Platform layers"] ?? 0;
          const add = s.runRate - plat;
          const rec = s.id === recommended;
          return (
            <g key={s.id}>
              <title>{`${s.id}. ${s.name}: ${fmtM(s.runRate)} (${fmtM(add)} add-on, ${fmtM(plat)} platform), ${fmtPct(s.pctTarget)} of target`}</title>
              <text x={0} y={y + barH / 2 + 6} className="value" style={{ fontSize: 18 }}>{s.id}</text>
              <path className="grow" style={{ transitionDelay: `${i * 140}ms` }}
                d={plat > 0 ? `M${x(0)},${y} H${x(add)} V${y + barH} H${x(0)} Z` : roundedRight(x(0), y, x(add) - x(0), barH, 4)}
                fill="var(--series-2)" />
              {plat > 0 && (
                <path className="grow" style={{ transitionDelay: `${i * 140 + 120}ms` }}
                  d={`M${x(add) + 2},${y} H${x(s.runRate) - 4} Q${x(s.runRate)},${y} ${x(s.runRate)},${y + 4} V${y + barH - 4} Q${x(s.runRate)},${y + barH} ${x(s.runRate) - 4},${y + barH} H${x(add) + 2} Z`}
                  fill="var(--series-1)" />
              )}
              <text x={x(s.runRate) + 8} y={y + barH / 2 + 5} className="value fade halo">{`${fmtM(s.runRate)} · ${fmtPct(s.pctTarget)}`}</text>
              <text x={x(0)} y={y + barH + 17} className={`halo ${rec ? "value" : "label-muted"}`} style={rec ? { fontSize: 12 } : undefined}>
                {s.name}{rec ? " (recommended)" : ""}
              </text>
            </g>
          );
        })}
        <text x={x(target)} y={top - 18} className="label" textAnchor="middle">{`Target ${fmtM(target)}`}</text>
      </svg>
      <div className="legend">
        <span><i style={{ background: "var(--series-2)" }} />Add-on: duplicate work</span>
        <span><i style={{ background: "var(--series-1)" }} />Platform: narrow management layer</span>
      </div>
      <details className="numbers">
        <summary>Show the numbers by lever</summary>
        <table>
          <thead><tr><th>Lever</th>{scenarios.map((s) => <th key={s.id} className="r">{s.id}</th>)}</tr></thead>
          <tbody>
            {Object.keys(scenarios[0].byLever).map((l) => (
              <tr key={l}><td>{l}</td>{scenarios.map((s) => <td key={s.id} className="r">{fmtM(s.byLever[l], 2)}</td>)}</tr>
            ))}
            <tr><td><b>Total run-rate savings</b></td>{scenarios.map((s) => <td key={s.id} className="r"><b>{fmtM(s.runRate, 2)}</b></td>)}</tr>
          </tbody>
        </table>
      </details>
    </div>
  );
}
