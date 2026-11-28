import type { Metadata } from "next";
import c from "@/data/case.json";
import { fmtM } from "@/lib/format";

export const metadata: Metadata = { title: "Methods toolkit" };

type Stage = { stage: string; inCase: string; href: string };
const PHASES: { phase: string; deliverable: string; stages: Stage[] }[] = [
  { phase: "Phase 1: Prepare Approach", deliverable: "Change management strategy: the case page and the deck", stages: [
    { stage: "Define Success", inCase: "Reach the synergy target without cutting the roles the deal is buying.", href: "/case/#buys" },
    { stage: "Define Impact", inCase: "The change impact map: every group rated on work, skills, manager and job security.", href: "/case/#people" },
    { stage: "Define Approach", inCase: "Scenario B, with its two conditions: test the layer and confirm who takes help-desk calls.", href: "/case/#scenarios" },
  ] },
  { phase: "Phase 2: Manage Change", deliverable: "Master change plan: interviews, pilot, learning tracks", stages: [
    { stage: "Plan and Act", inCase: "Thirty interviews, then three learning tracks for the groups B changes most.", href: "/playbook/interviews/" },
    { stage: "Track Performance", inCase: "The Finance pilot's four measures, fixed before it starts.", href: "/case/#layers" },
    { stage: "Adapt Actions", inCase: "Decision rules set in advance: keep the layer if leaders own multi-year work; keep the help desk if no one takes the calls.", href: "/case/#layers" },
  ] },
  { phase: "Phase 3: Sustain Outcomes", deliverable: "Closeout: ownership handed to the business", stages: [
    { stage: "Review Performance", inCase: "Kirkpatrick's four levels, and savings against the 40/80/100% ramp.", href: "/case/#people" },
    { stage: "Activate Sustainment", inCase: "Spaced recall on days 1, 3, 7 and 21; retention awards for the people the business can't lose.", href: "/case/#people" },
    { stage: "Transfer Ownership", inCase: "Kept specialists teach the device business to platform teams, then step back.", href: "/case/#skills" },
  ] },
];

const ELEMENTS = ["Awareness", "Desire", "Knowledge", "Ability", "Reinforcement"] as const;
type Row = { group: string; size: string; cells: Record<(typeof ELEMENTS)[number], string>; barrier: string };

export default function Methods() {
  const impact = c.people.impact;
  const n = (prefix: string) => impact.find((r) => r.group.startsWith(prefix))?.positions ?? 0;
  const B = c.scenarios.find((s) => s.id === "B")!;
  const ROWS: Row[] = [
    { group: "Add-on people kept in consolidated areas", size: `${n("Add-on: kept in a consolidated area")} people`, barrier: "Desire",
      cells: {
        Awareness: "Why their area joins a platform function, told to them before the general announcement.",
        Desire: "Same job inside a larger function. The barrier: colleagues leaving around them.",
        Knowledge: "The platform's systems and policies, and who their manager is now.",
        Ability: "Shadow a platform counterpart, then swap seats with them watching.",
        Reinforcement: "A 90-day check-in with the new manager; recognition inside the merged team.",
      } },
    { group: "Department leaders who take on a merged team", size: `${n("Platform: department leaders who take on")} people`, barrier: "Ability",
      cells: {
        Awareness: "Why spans of 3 become 6–9, and that it's piloted before it's rolled out.",
        Desire: "A bigger role. The barrier: fear of overload, which the pilot tests honestly.",
        Knowledge: "Coaching one-to-ones; which decisions now belong to regional leaders.",
        Ability: "Weekly one-to-ones with every regional leader; a daily habit of asking \"What would you do?\"",
        Reinforcement: "The pilot's four measures: decision speed, one-to-one time, an engagement pulse, regretted attrition.",
      } },
    { group: "Sellers on both sides", size: `${n("Platform: sales") + n("Add-on: sales")} people`, barrier: "Knowledge",
      cells: {
        Awareness: "The full-stack idea: customers buy the software and the device from one company.",
        Desire: "Credit for joint deals, to be confirmed with sales leadership.",
        Knowledge: "The other company's product, in the customer's words.",
        Ability: "Joint account calls; a five-minute daily product drill.",
        Reinforcement: "Pipeline from joint calls tracked and wins shared each month.",
      } },
  ];
  const OTHER: [string, string, string, string][] = [
    ["Spans and layers", "McKinsey's manager archetypes", "Is each manager's team the right size for the work?", "/method/"],
    ["Levels of work", "Elliott Jaques, Requisite Organization", "Does each layer add a distinct level of work?", "/case/#layers"],
    ["Job architecture", "U.S. SOC codes and O*NET", "Which jobs are the same across two companies?", "/method/"],
    ["Learning evaluation", "Kirkpatrick's four levels", "Did the learning change behavior and results?", "/case/#people"],
    ["Safe-to-fail pilots", "Kegan and Lahey, Immunity to Change", "What result would prove the design wrong?", "/case/#layers"],
    ["Adult development", "Kegan; Rooke and Torbert", "Is a role bigger, or just wider?", "/case/#layers"],
  ];
  return (
    <div className="wrap">
      <section className="method-hero">
        <p><a href="/playbook/">The playbook</a> · methods</p>
        <h1>Methods toolkit</h1>
        <p className="lede">
          The named methods behind the playbook, and exactly where each one shows up in the case. Change management follows
          Prosci&apos;s methodology: its 3-Phase Process for the organization and its ADKAR® Model for each person.
        </p>
      </section>

      <section className="case-full">
        <h2>Prosci&apos;s 3-Phase Process, applied to scenario B</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          Each stage below points to the part of the case that does that work. Scenario B saves {fmtM(B.runRate)} a year, and the
          process is how those savings survive the people side.
        </p>
        <div className="prosci">
          {PHASES.map((p) => (
            <div key={p.phase} className="prosci-phase">
              <h3>{p.phase}</h3>
              <ol>
                {p.stages.map((s) => (
                  <li key={s.stage}><b>{s.stage}</b><span>{s.inCase} <a href={s.href}>See it</a></span></li>
                ))}
              </ol>
              <p className="prosci-del"><b>Deliverable</b>{p.deliverable}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="case-full">
        <h2>ADKAR® assessment: the three groups B changes most</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          ADKAR describes what one person needs to make a change: Awareness, Desire, Knowledge, Ability and Reinforcement. A plan
          fails at the first element that&apos;s missing, so each group&apos;s likely barrier point is marked.
        </p>
        <div className="compare-wrap">
          <table className="compare adkar">
            <caption className="viz-title">What each group needs, element by element</caption>
            <thead>
              <tr><th scope="col">Group</th>{ELEMENTS.map((e) => <th scope="col" key={e}>{e}</th>)}</tr>
            </thead>
            <tbody>
              {ROWS.map((r) => (
                <tr key={r.group}>
                  <th scope="row">{r.group}<span className="impact-what">{r.size}</span></th>
                  {ELEMENTS.map((e) => (
                    <td key={e} className={e === r.barrier ? "barrier" : undefined}>
                      {e === r.barrier && <span className="barrier-tag">Likely barrier</span>}{r.cells[e]}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="case-full">
        <h2>Other methods in the case</h2>
        <table className="assumptions">
          <thead><tr><th scope="col">Method</th><th scope="col">Source</th><th scope="col">The question it answers</th><th scope="col">In the case</th></tr></thead>
          <tbody>
            {OTHER.map(([m, s, q, h]) => <tr key={m}><th scope="row">{m}</th><td>{s}</td><td>{q}</td><td><a href={h}>See it</a></td></tr>)}
          </tbody>
        </table>
        <p className="muted small" style={{ marginTop: "1.5rem", maxWidth: "var(--measure)" }}>
          Prosci® and ADKAR® are registered trademarks of Prosci, Inc. This page applies the publicly described models to a personal
          case study. It is not Prosci material, and it implies no certification.
        </p>
      </section>
    </div>
  );
}
