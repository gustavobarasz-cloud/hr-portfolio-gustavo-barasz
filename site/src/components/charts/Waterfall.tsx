"use client";
import { useState } from "react";
import { fmtM } from "@/lib/format";

type Pnl = { revenue: number; costOfRevenue: number; rd: number; sga: number; coreOperatingIncome: number; da: number; ebitda: number; peopleCost: number; peopleShareOfCost: number };

/** Waterfall from revenue to EBITDA. Totals in the company's color, costs in neutral gray. */
export default function Waterfall({ platform, addon, names }: { platform: Pnl; addon: Pnl; names: { platform: string; addon: string } }) {
  const [which, setWhich] = useState<"platform" | "addon">("platform");
  const p = which === "platform" ? platform : addon;
  const color = which === "platform" ? "var(--series-1)" : "var(--series-2)";
  const steps = [
    { label: "Revenue", start: 0, end: p.revenue, total: true },
    { label: "Cost of revenue", start: p.revenue, end: p.revenue - p.costOfRevenue },
    { label: "R&D", start: p.revenue - p.costOfRevenue, end: p.revenue - p.costOfRevenue - p.rd },
    { label: "SG&A", start: p.revenue - p.costOfRevenue - p.rd, end: p.coreOperatingIncome },
    { label: "Core op. income", start: 0, end: p.coreOperatingIncome, total: true },
    { label: "+ D&A", start: p.coreOperatingIncome, end: p.ebitda },
    { label: "EBITDA", start: 0, end: p.ebitda, total: true },
  ];
  const W = 560, H = 290, top = 20, bottom = 54, left = 8;
  const lo = Math.min(0, ...steps.map((s) => Math.min(s.start, s.end)));
  const hi = Math.max(...steps.map((s) => Math.max(s.start, s.end)));
  const y = (v: number) => top + ((hi - v) / (hi - lo)) * (H - top - bottom);
  const colW = (W - left) / steps.length, barW = Math.min(24 * 1.6, colW * 0.55);
  return (
    <div className="chart">
      <div className="toggle" role="group" aria-label="Choose company">
        <button aria-pressed={which === "platform"} onClick={() => setWhich("platform")}>{names.platform}</button>
        <button aria-pressed={which === "addon"} onClick={() => setWhich("addon")}>{names.addon}</button>
      </div>
      <svg viewBox={`0 0 ${W} ${H}`} role="img" aria-label={`P&L waterfall for ${which === "platform" ? names.platform : names.addon}`}>
        <line x1={left} x2={W} y1={y(0)} y2={y(0)} className="axis" />
        {steps.map((s, i) => {
          const cx = left + colW * i + colW / 2;
          const yTop = y(Math.max(s.start, s.end)), h = Math.max(1.5, Math.abs(y(s.start) - y(s.end)));
          const val = s.total ? s.end : s.end - s.start;
          return (
            <g key={s.label}>
              <title>{`${s.label}: ${fmtM(val)}`}</title>
              <rect x={cx - barW / 2} y={yTop} width={barW} height={h} rx={3} fill={s.total ? color : "var(--neutral-mark)"} />
              <text x={cx} y={yTop - 6} textAnchor="middle" className="value" fontSize={12}>{s.total ? fmtM(val) : (val < 0 ? `−${fmtM(-val)}` : `+${fmtM(val)}`)}</text>
              <text x={cx} y={H - bottom + 20} textAnchor="middle" className="label-muted" fontSize={11}>{s.label}</text>
            </g>
          );
        })}
      </svg>
      <p className="viz-sub" style={{ marginTop: "0.25rem" }}>
        People cost, fully loaded: {fmtM(p.peopleCost)}, which is {Math.round(p.peopleShareOfCost * 100)}% of all costs.
      </p>
    </div>
  );
}
