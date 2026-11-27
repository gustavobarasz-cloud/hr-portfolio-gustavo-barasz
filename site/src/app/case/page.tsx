import type { Metadata } from "next";
import type { ReactNode } from "react";
import method from "@/data/method.json";
import c from "@/data/case.json";
import InView from "@/components/InView";
import Co from "@/components/Co";
import RoleGroups from "@/components/charts/RoleGroups";
import ScenarioBars from "@/components/charts/ScenarioBars";
import ScenarioModeler from "@/components/ScenarioModeler";
import type { ModelerData } from "@/lib/modeler";
import { fmtInt, fmtM, fmtPct, fmtX } from "@/lib/format";

export const metadata: Metadata = { title: "The case" };

function Block({ id, title, children, visual, vizTitle, vizSub }: {
  id: string; title: string; children: ReactNode; visual: ReactNode; vizTitle: string; vizSub?: string;
}) {
  return (
    <section className="step" aria-labelledby={id}>
      <div className="step-text">
        <h2 id={id}>{title}</h2>
        {children}
      </div>
      <InView className="step-visual">
        <p className="viz-title">{vizTitle}</p>
        {vizSub && <p className="viz-sub">{vizSub}</p>}
        {visual}
      </InView>
    </section>
  );
}

type S = (typeof c.scenarios)[number];
const rng = (r: number[]) => (r[0] === r[1] ? String(r[0]) : `${r[0]}–${r[1]}`);
const ROWS: { label: string; get: (s: S) => string; group?: string }[] = [
  { group: "People", label: "Positions removed", get: (s) => `${s.positionsRemoved} (${s.addonRemoved} add-on, ${s.platformRemoved} platform)` },
  { label: "Share of the add-on workforce", get: (s) => fmtPct(s.addonShare) },
  { label: "Capability roles removed", get: (s) => String(s.capabilityRemoved) },
  { label: "Sales roles removed", get: (s) => String(s.salesRemoved) },
  { group: "Money", label: "Run-rate savings", get: (s) => fmtM(s.runRate) },
  { label: "Share of the synergy target", get: (s) => fmtPct(s.pctTarget) },
  { label: "Year-1 savings (40% ramp)", get: (s) => fmtM(s.ramp[0]) },
  { label: "One-time cost", get: (s) => fmtM(s.oneTime) },
  { label: "…severance and benefits", get: (s) => fmtM(s.severance) },
  { label: "…retention awards", get: (s) => `${fmtM(s.retention)} (${s.retentionRecipients} people)` },
  { label: "…systems, program office, advisors", get: (s) => fmtM(s.other) },
  { label: "One-time cost ÷ run-rate savings", get: (s) => fmtX(s.oneTimeX) },
  { label: "Payback", get: (s) => `${s.payback.toFixed(1)} years` },
  { group: "Deal", label: "Combined EBITDA at full run rate", get: (s) => fmtM(s.ebitdaRunRate) },
  { label: "Price ÷ (add-on EBITDA + savings)", get: (s) => fmtX(s.multiple) },
  { group: "Organization", label: "Department-leader spans", get: (s) => rng(s.deptLeaderSpan) },
  { label: "Function-head spans", get: (s) => rng(s.functionHeadSpan) },
  { label: "HR staff per 100 employees after", get: (s) => s.hrPer100.toFixed(1) },
];

export default function CasePage() {
  const n = method.names;
  const sc = Object.fromEntries(c.scenarios.map((s) => [s.id, s])) as Record<string, S>;
  const A = sc.A, B = sc.B, C = sc.C;
  const protectedN = c.groups.find((g) => g.protected)!.positions;
  const dept = method.layers.find((l) => l.layer === 3)!;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Where the {fmtM(c.target)} comes from</h1>
        <p className="lede">
          <Co>{n.sponsor}</Co> paid {fmtM(c.price)} for <Co>{n.addon}</Co>, a hardware maker that barely breaks even. The price only
          makes sense if the combined company saves {fmtM(c.target)} a year. Three integration scenarios test how much of that the
          workforce can deliver, at what one-time cost, and without cutting what the fund bought.
        </p>
        <p><a href="#modeler">Build your own scenario</a> · <a href="/method/">How every number here was built</a></p>
      </section>

      <Block id="buys" title="Start with what the deal buys"
        vizTitle={`${n.addon}: ${c.addonPositions} positions by role group`}
        vizSub="Each position is compared with work the platform already does"
        visual={<RoleGroups groups={c.groups} total={c.addonPositions} />}>
        <p>
          {fmtInt(protectedN)} of the {c.addonPositions} positions are the reason for the deal: hardware engineers, the factory, the
          supply chain, field service and the software developers who write the device code. No scenario touches them.
        </p>
        <p>
          The other {c.addonPositions - protectedN} do work <Co>{n.platform}</Co> already does: finance, HR, IT support, marketing,
          office support and leadership. On the platform side, the {dept.positions} department leaders found in the org chart,
          most with 3 direct reports, are the second source.
        </p>
        <div className="why"><b>Why it matters</b>A cost case that starts with &ldquo;cut 10% everywhere&rdquo; cuts the engineers too.
          Starting from what the deal buys protects it by design.</div>
      </Block>

      <Block id="scenarios" title="Three ways to integrate"
        vizTitle="Run-rate savings by scenario"
        vizSub={`Against the ${fmtM(c.target)} target: 8% of the add-on's revenue`}
        visual={<ScenarioBars scenarios={c.scenarios} target={c.target} recommended={c.recommended} />}>
        <p>
          Each scenario is a setting on seven levers, and each setting removes a named list of roles. That way every dollar traces back
          to a position, not a percentage.
        </p>
        <p>
          <b>A. {A.name}.</b> Finance, HR and IT support move to the platform. {A.positionsRemoved} roles, {fmtM(A.runRate)}: only{" "}
          {fmtPct(A.pctTarget)} of the target. The price would be {fmtX(A.multiple, 0)} the add-on&apos;s earnings plus savings, against {fmtX(B.multiple, 0)} in B.
        </p>
        <p>
          <b>B. {B.name}.</b> A, plus merged marketing, office support and leadership, plus department leaders merged in pairs on the
          platform. {B.positionsRemoved} roles, {fmtM(B.runRate)}: {fmtPct(B.pctTarget)} of the target.
        </p>
        <p>
          <b>C. {C.name}.</b> Everything in B, deeper, and it reaches sales and the add-on&apos;s CEO. {C.positionsRemoved} roles,{" "}
          {fmtM(C.runRate)}, but it removes {fmtPct(C.addonShare)} of the company the fund just bought.
        </p>
      </Block>

      <section className="case-full" aria-labelledby="rec">
        <h2 id="rec">Recommendation: scenario B</h2>
        <div className="case-cols">
          <div>
            <p>
              B reaches the target from workforce changes alone and keeps every engineer, factory worker and seller. It also fixes the
              narrow layer in the org chart: merged department leaders run {B.deptLeaderSpan[0]}–{B.deptLeaderSpan[1]} regional leaders,
              inside McKinsey&apos;s coach and supervisor ranges. One-time costs of {fmtM(B.oneTime)} pay back in {B.payback.toFixed(1)} years.
            </p>
            <p>
              C looks better on paper, but it cuts sellers the cross-sell plan depends on and takes out almost a quarter of the add-on.
              That is how integration savings come back as attrition and lost revenue.
            </p>
          </div>
          <div>
            <div className="why"><b>The trade-off B accepts</b>After the merge, function heads lead {B.functionHeadSpan[0]}–{B.functionHeadSpan[1]} senior
              leaders. Removing the layer instead would give them 12–18 direct reports: McKinsey&apos;s facilitator range (11–15), meant for
              standardized work, and past it for Technology.</div>
            <div className="why"><b>Capacity check</b>After B the combined company still has {B.hrPer100.toFixed(1)} HR staff per 100
              employees, more than twice SHRM&apos;s median of {c.hrBenchmarkPer100}. The platform can take on the add-on&apos;s HR work
              without hiring. That surplus is a separate opportunity, left out of this case on purpose.</div>
          </div>
        </div>

        <InView className="compare-wrap">
          <table className="compare">
            <caption className="viz-title">The three scenarios side by side</caption>
            <thead>
              <tr><th scope="col"><span className="sr-only">Measure</span></th>
                {c.scenarios.map((s) => <th scope="col" key={s.id} className={s.id === c.recommended ? "rec" : undefined}>{s.id}. {s.name}</th>)}</tr>
            </thead>
            <tbody>
              {ROWS.map((r) => (
                <tr key={r.label} className={r.group ? "group-start" : undefined}>
                  <th scope="row">{r.group && <span className="group">{r.group}</span>}{r.label}</th>
                  {c.scenarios.map((s) => <td key={s.id} className={s.id === c.recommended ? "rec" : undefined}>{r.get(s)}</td>)}
                </tr>
              ))}
            </tbody>
          </table>
        </InView>

        <div className="compare-cards" aria-label="The three scenarios, one card each">
          {[...c.scenarios].sort((a, b) => (a.id === c.recommended ? -1 : b.id === c.recommended ? 1 : a.id.localeCompare(b.id))).map((s) => (
            <div key={s.id} className={`scard${s.id === c.recommended ? " rec" : ""}`}>
              <h3>{s.id}. {s.name}{s.id === c.recommended ? " (recommended)" : ""}</h3>
              <dl>
                {ROWS.filter((r) => !r.label.startsWith("…")).map((r) => (
                  <div key={r.label}><dt>{r.label}</dt><dd>{r.get(s)}</dd></div>
                ))}
              </dl>
            </div>
          ))}
        </div>

        <div className="interview" style={{ maxWidth: "var(--measure)", marginTop: "2rem" }}>
          <b>In one line</b>
          &ldquo;B gets to the target without touching anything the fund paid for. C saves more on paper, but it cuts the sellers and a
          quarter of the business, and that&apos;s where synergies leak back out.&rdquo;
        </div>
      </section>

      <section className="case-full" id="modeler" aria-labelledby="modeler-h">
        <h2 id="modeler-h">Build your own scenario</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          Start from A, B or C and change any lever. Savings, one-time costs, payback and the org-chart effects recalculate from the
          same role lists and assumptions as the scenarios above.
        </p>
        <ScenarioModeler data={c.modeler as ModelerData} target={c.target} price={c.price} combinedEbitda={c.combinedEbitda}
          addonPositions={c.addonPositions} recommended={c.recommended}
          scenarioNames={Object.fromEntries(c.scenarios.map((s) => [s.id, s.name]))} />
      </section>

      <section className="case-full" aria-labelledby="assume">
        <h2 id="assume">Assumptions, and where each one comes from</h2>
        <table className="assumptions">
          <thead><tr><th scope="col">Assumption</th><th scope="col">Value</th><th scope="col">Source</th></tr></thead>
          <tbody>
            {c.assumptions.map((a) => <tr key={a.item}><th scope="row">{a.item}</th><td>{a.value}</td><td>{a.source}</td></tr>)}
          </tbody>
        </table>
        <p className="muted small" style={{ marginTop: "1rem" }}>
          Savings count filled positions only, at market pay times the benefits load. Vacant seats removed in a scenario save nothing
          against the baseline, which never paid for them.
        </p>
      </section>
    </div>
  );
}
