import { fmtInt } from "@/lib/format";
import { roundedRight } from "./Funnel";

type Group = { group: string; positions: number; protected: boolean };

/** Add-on positions by role group. Orange = protected capability (what the deal buys); gray = work the platform already does. */
export default function RoleGroups({ groups, total }: { groups: Group[]; total: number }) {
  const W = 560, rowH = 40, barH = 20, labelW = 190, max = Math.max(...groups.map((g) => g.positions));
  const scale = (v: number) => (v / max) * (W - labelW - 60);
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${groups.length * rowH}`} role="img"
        aria-label={`${total} add-on positions by role group; ${groups.filter((g) => g.protected).map((g) => g.positions)[0]} protected`}>
        {groups.map((g, i) => {
          const y = i * rowH;
          return (
            <g key={g.group}>
              <title>{`${g.group}: ${fmtInt(g.positions)} positions`}</title>
              <text x={0} y={y + 6 + barH / 2 + 4} className={g.protected ? "value" : "label"}>{g.group}</text>
              <path className="grow" style={{ transitionDelay: `${i * 90}ms` }}
                d={roundedRight(labelW, y + 6, scale(g.positions), barH, 4)}
                fill={g.protected ? "var(--series-2)" : "var(--neutral-mark)"} />
              <text x={labelW + scale(g.positions) + 8} y={y + 6 + barH / 2 + 4} className="value fade">{fmtInt(g.positions)}</text>
            </g>
          );
        })}
      </svg>
      <div className="legend">
        <span><i style={{ background: "var(--series-2)" }} />Protected: what the deal buys</span>
        <span><i style={{ background: "var(--neutral-mark)" }} />Work the platform already does</span>
      </div>
      <details className="numbers">
        <summary>Show the numbers</summary>
        <table>
          <thead><tr><th>Role group</th><th className="r">Positions</th></tr></thead>
          <tbody>{groups.map((g) => <tr key={g.group}><td>{g.group}</td><td className="r">{g.positions}</td></tr>)}</tbody>
        </table>
      </details>
    </div>
  );
}
