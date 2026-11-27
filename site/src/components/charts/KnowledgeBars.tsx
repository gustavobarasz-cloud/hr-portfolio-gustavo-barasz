type K = { area: string; platform: number; addon: number; gap: number };

/**
 * Diverging bars around zero: knowledge areas where the add-on's jobs need more (orange, right)
 * and where the platform's jobs need more (blue, left). O*NET Knowledge level, 0-7, headcount-weighted.
 */
export default function KnowledgeBars({ addonAhead, platformAhead }: { addonAhead: K[]; platformAhead: K[] }) {
  const rows = [...addonAhead.map((k) => ({ ...k, side: "add" })), ...platformAhead.map((k) => ({ ...k, side: "plat" }))];
  const W = 560, rowH = 30, barH = 16, mid = W / 2, top = 22;
  const max = Math.max(...rows.map((r) => Math.abs(r.gap)));
  const len = (g: number) => (Math.abs(g) / max) * (mid - 150);
  const H = top + rows.length * rowH + 14;
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label="Knowledge areas where each company's jobs need more, by O*NET level gap">
        <text x={mid - 8} y={12} className="label-muted" textAnchor="end">Platform jobs need more</text>
        <text x={mid + 8} y={12} className="label-muted">Add-on jobs need more</text>
        {rows.map((r, i) => {
          const y = top + i * rowH + (r.side === "plat" ? 14 : 0);
          const w = len(r.gap);
          const add = r.side === "add";
          return (
            <g key={r.area}>
              <title>{`${r.area}: add-on ${r.addon.toFixed(1)}, platform ${r.platform.toFixed(1)} (gap ${r.gap > 0 ? "+" : ""}${r.gap.toFixed(2)})`}</title>
              <path className="grow" style={{ transformOrigin: add ? "left center" : "right center", transitionDelay: `${i * 70}ms` }}
                d={add
                  ? `M${mid},${y} H${mid + w - 4} Q${mid + w},${y} ${mid + w},${y + 4} V${y + barH - 4} Q${mid + w},${y + barH} ${mid + w - 4},${y + barH} H${mid} Z`
                  : `M${mid},${y} H${mid - w + 4} Q${mid - w},${y} ${mid - w},${y + 4} V${y + barH - 4} Q${mid - w},${y + barH} ${mid - w + 4},${y + barH} H${mid} Z`}
                fill={add ? "var(--series-2)" : "var(--series-1)"} />
              <text x={add ? mid + w + 6 : mid - w - 6} y={y + barH / 2 + 4} className="label" textAnchor={add ? "start" : "end"}>
                {r.area} <tspan className="label-muted">{`${r.gap > 0 ? "+" : "−"}${Math.abs(r.gap).toFixed(1)}`}</tspan>
              </text>
            </g>
          );
        })}
        <line x1={mid} x2={mid} y1={top - 4} y2={H - 6} className="axis" />
      </svg>
      <div className="legend">
        <span><i style={{ background: "var(--series-2)" }} />Tank &amp; Dozer&apos;s jobs need more</span>
        <span><i style={{ background: "var(--series-1)" }} />Switch &amp; Apoc&apos;s jobs need more</span>
      </div>
      <details className="numbers">
        <summary>Show the numbers</summary>
        <table>
          <thead><tr><th>Knowledge area</th><th className="r">Platform</th><th className="r">Add-on</th><th className="r">Gap</th></tr></thead>
          <tbody>{rows.map((r) => <tr key={r.area}><td>{r.area}</td><td className="r">{r.platform.toFixed(2)}</td><td className="r">{r.addon.toFixed(2)}</td><td className="r">{r.gap.toFixed(2)}</td></tr>)}</tbody>
        </table>
      </details>
    </div>
  );
}
