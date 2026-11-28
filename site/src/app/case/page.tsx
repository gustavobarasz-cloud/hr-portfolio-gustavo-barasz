import type { Metadata } from "next";
import type { ReactNode } from "react";
import method from "@/data/method.json";
import c from "@/data/case.json";
import InView from "@/components/InView";
import Co from "@/components/Co";
import RoleGroups from "@/components/charts/RoleGroups";
import ScenarioBars from "@/components/charts/ScenarioBars";
import ScenarioModeler from "@/components/ScenarioModeler";
import ImpactMap from "@/components/charts/ImpactMap";
import KnowledgeBars from "@/components/charts/KnowledgeBars";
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

type Track = { track: string; who: string; tell: string; move: string; drill: string; pilot: string; recall: string; watch: string };
const LEARN: Track[] = [
  { track: "Sell the other company's product", who: "Sellers on both sides",
    tell: "A seller can explain, in the customer's words, which problem the other product solves and when it's the wrong fit.",
    move: "Joint account calls: one seller from each company, the owner leads, the other covers their product.",
    drill: "Five minutes a day: one customer question about the other product, answered aloud, checked against the product sheet.",
    pilot: "One region cross-sells for six weeks. Assumption: joint calls raise pipeline. Proven wrong if pipeline is flat and call time doubles.",
    recall: "Four short product questions on days 1, 3, 7 and 21. For memory, not grading.",
    watch: "Pushing a product the customer doesn't need to hit a cross-sell number." },
  { track: "Serve a hardware business", who: "Platform teams absorbing add-on work",
    tell: "A month-end close, a hire or a support ticket from the plant is handled without escalating to the add-on specialist.",
    move: "Shadow the kept add-on specialist through one full cycle (a close, a hiring round), then swap seats with them watching.",
    drill: "One plant term a day (bill of materials, scrap, yield), used in a real message that day.",
    pilot: "Finance takes the first add-on close with the cost accountants watching. Proven wrong if errors or days-to-close rise.",
    recall: "Day 1, 3, 7 and 21: explain one plant process to a colleague in two minutes.",
    watch: "Specialists becoming permanent helpdesks for their old work, which burns them out and hides the gap." },
  { track: "Lead twice the team", who: "Department leaders who take on a merged team",
    tell: "Regional leaders bring decisions and leave with their own next step; the leader isn't the bottleneck.",
    move: "Weekly one-to-ones with every regional leader, built on questions; decisions pushed down by default.",
    drill: "Before answering a regional leader, ask one question first: \"What would you do?\"",
    pilot: "The Finance pilot above. Proven wrong if decisions slow down or regional leaders report less support.",
    recall: "Day 1, 3, 7 and 21: name one decision you handed down and what happened.",
    watch: "Coaching used to dodge decisions that really are the leader's to make." },
];
const LEARN_ROWS: [keyof Track, string][] = [
  ["tell", "What good looks like"], ["move", "The core practice"], ["drill", "Daily drill (5 min)"],
  ["pilot", "Safe-to-fail pilot"], ["recall", "Spaced recall"], ["watch", "Watch for"],
];

export default function CasePage() {
  const n = method.names;
  const sc = Object.fromEntries(c.scenarios.map((s) => [s.id, s])) as Record<string, S>;
  const A = sc.A, B = sc.B, C = sc.C;
  const protectedN = c.groups.find((g) => g.protected)!.positions;
  const dept = method.layers.find((l) => l.layer === 3)!;
  const p = c.people;
  const totalFilled = p.impact.reduce((s, r) => s + r.positions, 0);
  const grp = (prefix: string) => p.impact.find((r) => r.group.startsWith(prefix)) ?? { positions: 0 };
  const sharedOf = (a: string) => p.shared.find((s) => s.area === a)!;
  const sharePct = (a: string) => fmtPct(sharedOf(a).share);
  const teach = (role: string) => String(p.teachers.filter((t) => t.role === role).reduce((s, t) => s + t.n, 0));
  const itLight = c.levers.find((l) => l.lever === "IT infrastructure & support")!.options.find((o) => o.setting === "Light")!.runRate;
  const sig = p.layerSignals as Record<string, number>;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Where the {fmtM(c.target)} comes from</h1>
        <p className="lede">
          <Co>{n.sponsor}</Co> paid {fmtM(c.price)} for <Co>{n.addon}</Co>, a hardware maker that barely breaks even. The price only
          makes sense if the combined company saves {fmtM(c.target)} a year. Three integration scenarios test how much of that the
          workforce can deliver, at what one-time cost, and without cutting what the fund bought.
        </p>
        <p><a href="#modeler">Build your own scenario</a> · <a href="/downloads/Workforce_Integration_Model.xlsx">Download the Excel model</a> · <a href="/deck/">The deck</a> · <a href="/method/">How every number here was built</a></p>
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

        <InView className="compare-wrap scen">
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

        <div className="takeaway" style={{ maxWidth: "var(--measure)", marginTop: "2rem" }}>
          <b>In one line</b>
          B reaches the target without touching anything the fund paid for. C saves more on paper, but it cuts sellers and a quarter
          of the business, which is where synergies leak back out.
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

      <section className="case-full" id="people" aria-labelledby="people-h">
        <h2 id="people-h">What scenario B asks of people</h2>
        <div className="case-cols">
          <div>
            <p>
              B changes {fmtInt(totalFilled)} jobs very unevenly. {B.positionsRemoved} roles end. Most people see little beyond the
              announcement. The change concentrates in three groups, and that&apos;s where the plan spends its effort:
            </p>
            <ul className="tight">
              <li><b>{grp("Add-on: kept in a consolidated area").positions} add-on people kept in consolidated areas.</b> Same job, a new
                manager inside a platform function, and colleagues leaving.</li>
              <li><b>{grp("Platform: department leaders who take on").positions} department leaders who take on a merged team.</b> Twice
                the regional leaders, so less doing and more coaching.</li>
              <li><b>{grp("Platform: regional leaders with a new").positions} regional leaders with a new manager.</b> Same work, a new
                person to earn trust with.</li>
            </ul>
          </div>
          <div className="why"><b>How to read the map</b>Each group is rated on four things a change plan must answer for: the work
            itself, the skills it needs, who the manager is, and job security. Ratings follow written rules in the model, not a feel for
            each group.</div>
        </div>
        <InView className="compare-wrap"><p className="viz-title">Change impact by group, scenario B</p><ImpactMap rows={p.impact} /></InView>
      </section>

      <Block id="skills" title="Skills: a knowledge handover, not a reskilling"
        vizTitle="What each company's jobs need more of"
        vizSub="O*NET Knowledge level (0–7), weighted by each company's headcount"
        visual={<KnowledgeBars addonAhead={p.knowledge.addonAhead} platformAhead={p.knowledge.platformAhead} />}>
        <p>
          In the areas B consolidates, most add-on roles have the same occupation at the platform: {sharePct("Back office")} of back office,{" "}
          {sharePct("Business support")} of business support, {sharePct("Marketing & customer service")} of marketing and customer service.
          Sellers on both sides are mostly the same occupation too. Same occupation means the same skills: an accountant is an accountant.
        </p>
        <p>
          What differs is what each business runs on. The add-on&apos;s jobs need more engineering knowledge: physics, mechanical,
          engineering and technology. The platform&apos;s need more commercial knowledge: sales and marketing, customer service. That&apos;s
          the curriculum, in both directions.
        </p>
        <p>
          The teachers are already chosen. B keeps {teach("Accountants and Auditors")} cost accountants, an on-site HR partner, a
          compliance officer, {teach("Computer User Support Specialists")} help-desk staff and product marketing. Their knowledge of the
          device business is why they stay.
        </p>
      </Block>

      <section className="case-full" aria-labelledby="learn-h">
        <h2 id="learn-h">How the learning is designed</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          Each group gets the same six-part design. It turns knowledge into something people practice at work within a day, and it builds
          in a small test that could prove the design wrong. Results are tracked on Kirkpatrick&apos;s four levels: reaction, learning,
          behavior and business results.
        </p>
        <div className="compare-wrap">
          <table className="compare learn">
            <caption className="viz-title">Three learning tracks for scenario B</caption>
            <thead>
              <tr><th scope="col"><span className="sr-only">Part</span></th>
                {LEARN.map((l) => <th scope="col" key={l.track}>{l.track}<span className="impact-what">{l.who}</span></th>)}</tr>
            </thead>
            <tbody>
              {LEARN_ROWS.map(([k, label]) => (
                <tr key={k}><th scope="row">{label}</th>{LEARN.map((l) => <td key={l.track}>{l[k]}</td>)}</tr>
              ))}
            </tbody>
          </table>
        </div>
        <div className="flag-box">
          <b>Open question: the help desk</b>
          B moves 5 add-on help-desk roles to the platform&apos;s service desk, but only {sharedOf("IT infrastructure & support").same} of the
          add-on&apos;s {sharedOf("IT infrastructure & support").positions} IT support roles have a matching occupation at the platform. The
          platform&apos;s roster shows no help-desk jobs at all, so its support may be outsourced or sit inside other roles. Interviews must
          confirm who takes these calls before Day 1. If no one does, keep the help desk and B drops by {fmtM(itLight)}.
        </div>
      </section>

      <section className="case-full" id="layers" aria-labelledby="layers-h">
        <h2 id="layers-h">Test the layer before cutting it</h2>
        <div className="case-cols">
          <div>
            <p>
              Nearly half of B&apos;s savings ({fmtM(B.byLever["Platform layers"])} of {fmtM(B.runRate)}) come from merging department leaders. The organizational theorist
              Elliott Jaques gives the test: a management layer earns its place only if it adds a distinct level of work. He measured
              that level by time span, the longest piece of work a role is trusted to deliver, with natural boundaries near 3 months,
              1 year, 2 years and 5 years.
            </p>
            <p>
              <b>What the data shows.</b> All {sig["Department leaders outside Sales"]} department leaders outside Sales have exactly 3 direct
              reports, and all {sig["Their direct reports in total"]} of those reports are managers. The layer looks like it was built from a
              template rather than from the work. That points toward compression. It doesn&apos;t prove it. In a sample dataset like this one, that regularity is partly how the data was generated. With a real client, the same test applies to real reporting lines.
            </p>
            <p>
              <b>What only interviews can show.</b> Ask function heads and department leaders: &ldquo;What is the longest piece of work you&apos;re
              accountable for, and when would anyone know if it went wrong?&rdquo; If department leaders&apos; answers fall in the same band as
              their regional leaders&apos;, merge as B proposes. If they own work two or more years out that no one below them owns, keep the
              layer. B then reaches {fmtPct((B.runRate - B.byLever["Platform layers"]) / c.target)} of target, and the gap goes back to the levers.
            </p>
          </div>
          <div>
            <div className="why"><b>Pilot before rollout</b>Merge one function first. Finance goes from 4 department leaders to 2 for one
              quarter, and four measures are tracked: how fast decisions come back down, how often regional leaders get one-to-one time,
              a short engagement pulse, and regretted attrition. The pilot is set up so it can fail. It decides the other six functions.</div>
            <div className="why"><b>Who leads the merged teams</b>Leading 6–9 managers across a merger is a bigger job, not just a wider
              one. Adult-development research (Kegan; Rooke and Torbert) describes the shift as moving from mastering your own area to holding
              several competing priorities at once. Selection interviews probe it with behavioral questions, such as &ldquo;tell me about two
              goals you owned that conflicted.&rdquo; Nobody gets labeled with a stage.</div>
          </div>
        </div>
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
