import { fmtM, fmtX, fmtPct } from "@/lib/format";
import { roundedRight } from "./Funnel";

type Deal = { evToRevenue: number; unaffectedEV: number; premium: number; price: number; synergy: number; multipleBefore: number; multipleAfter: number };

/** The price, then what it costs per dollar of EBITDA before and after the savings land. */
export default function DealMath({ deal, addonEbitda, addonRevenue }: { deal: Deal; addonEbitda: number; addonRevenue: number }) {
  const W = 560, left = 190, max = 85;
  const x = (v: number) => (v / max) * (W - left - 60);
  const rows = [
    { label: "Before savings", sub: `${fmtM(deal.price)} ÷ ${fmtM(addonEbitda)} EBITDA`, v: deal.multipleBefore, color: "var(--neutral-mark)" },
    { label: "After savings land", sub: `÷ (${fmtM(addonEbitda)} + ${fmtM(deal.synergy)})`, v: deal.multipleAfter, color: "var(--series-2)" },
  ];
  return (
    <div className="chart">
      <p className="viz-sub" style={{ marginBottom: "0.25rem" }}>Purchase price</p>
      <p className="bignum">{fmtM(deal.price)}</p>
      <p className="viz-sub" style={{ marginTop: "0.5rem" }}>
        {fmtX(deal.evToRevenue, 2)} peer median value-to-revenue × {fmtM(addonRevenue)} revenue = {fmtM(deal.unaffectedEV)}, plus a {fmtPct(deal.premium, 1)} takeover premium
      </p>
      <p className="viz-title" style={{ marginTop: "1.5rem" }}>Price per dollar of EBITDA</p>
      <svg viewBox={`0 0 ${W} 110`} role="img" aria-label="Price to EBITDA multiple before and after savings">
        {rows.map((r, i) => {
          const y = 10 + i * 50;
          return (
            <g key={r.label}>
              <title>{`${r.label}: ${fmtX(r.v)}`}</title>
              <text x={0} y={y + 12} className="label">{r.label}</text>
              <text x={0} y={y + 28} className="label-muted">{r.sub}</text>
              <path className="grow" d={roundedRight(left, y + 2, x(r.v), 22, 4)} fill={r.color} />
              <text x={left + x(r.v) + 8} y={y + 18} className="value fade">{fmtX(r.v)}</text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}
