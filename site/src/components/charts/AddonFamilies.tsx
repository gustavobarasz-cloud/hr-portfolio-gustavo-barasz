import { roundedRight } from "./Funnel";

type Fam = { family: string; addon: number; platform: number; overlap: boolean };

/** The add-on's 300 positions by job family, split into families the platform already has vs new capabilities. */
export default function AddonFamilies({ families, platformName }: { families: Fam[]; platformName: string }) {
  const groups = [
    { title: `Also found at ${platformName}`, rows: families.filter((f) => f.overlap) },
    { title: "New capability for the combined company", rows: families.filter((f) => !f.overlap) },
  ];
  const W = 560, left = 210, rowH = 24, max = Math.max(...families.map((f) => f.addon));
  const x = (v: number) => (v / max) * (W - left - 40);
  let y = 0;
  const parts: React.ReactNode[] = [];
  groups.forEach((g, gi) => {
    const sum = g.rows.reduce((a, r) => a + r.addon, 0);
    y += gi === 0 ? 16 : 30;
    parts.push(<text key={`h${gi}`} x={0} y={y} className="label" fontWeight={600}>{`${g.title} · ${sum} positions`}</text>);
    y += 10;
    g.rows.forEach((r, i) => {
      const yy = y + i * rowH;
      parts.push(
        <g key={r.family}>
          <title>{`${r.family}: ${r.addon} add-on positions${r.overlap ? `; ${r.platform} at the platform` : ""}`}</title>
          <text x={0} y={yy + 14} className="label-muted">{r.family}</text>
          <path className="grow" style={{ transitionDelay: `${(gi * 6 + i) * 60}ms` }} d={roundedRight(left, yy + 3, x(r.addon), 14, 4)}
            fill="var(--series-2)" />
          <text x={left + x(r.addon) + 6} y={yy + 14} className="value fade">{r.addon}</text>
        </g>
      );
    });
    y += g.rows.length * rowH;
  });
  return (
    <div className="chart">
      <svg viewBox={`0 0 ${W} ${y + 6}`} role="img" aria-label="Add-on positions by job family">{parts}</svg>
    </div>
  );
}
