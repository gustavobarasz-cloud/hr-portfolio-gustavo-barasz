import type { Metadata } from "next";
import Co from "@/components/Co";
import method from "@/data/method.json";
import c from "@/data/case.json";
import { fmtM } from "@/lib/format";

const IT_LIGHT = c.levers.find((l) => l.lever === "IT infrastructure & support")!.options.find((o) => o.setting === "Light")!.runRate;

export const metadata: Metadata = { title: "Interview guide" };

const SAMPLE: [string, number, string][] = [
  ["Platform function heads", 4, "How long the work they hand department leaders runs, and what only that layer decides"],
  ["Platform department leaders", 8, "Four of the pairs B proposes to merge: what each one owns that the other doesn't"],
  ["Platform regional leaders", 6, "Under those pairs: what they take to their department leader, and how often"],
  ["Platform team leads that absorb add-on work", 4, "Finance, HR, IT and marketing: spare capacity, and who takes help-desk calls today"],
  ["Add-on leaders", 3, "CEO, operations head, engineering head: what would break, and who the business can't lose"],
  ["Add-on specialists B keeps", 3, "A cost accountant, the HR partner and a help-desk lead: what only they know"],
  ["Sellers, one from each company", 2, "Whether the same buyers buy both products"],
];

const PROTOCOL: [string, string, string][] = [
  ["0–5 min", "Open", "Who I am, why we're talking, what happens to the notes (themes, never names), and that any question can be skipped."],
  ["5–10", "Baseline", "\"Walk me through last week.\" Hear their normal before asking about change, so later answers have something to be compared with."],
  ["10–25", "Work and decisions", "The longest piece of work they own; decisions they make versus pass up; handoffs in and out; where work waits."],
  ["25–35", "Skills and capacity", "What someone new would need to learn; what only they know; how full the week is, and what gets dropped first."],
  ["35–42", "The change", "What would break under the proposed structure; what they'd protect; who else we should talk to."],
  ["42–45", "Play back", "Repeat back the three most important things heard, in their words, and ask what was missed or misheard."],
];

const QUESTIONS: [string, string, string][] = [
  ["What's the longest piece of work you're accountable for, and when would anyone know if it went wrong?",
    "Level of work: Jaques' time span", "A horizon in months or years, not tasks. Compare across layers."],
  ["Which decisions do you make yourself, and which do you take to your manager?",
    "Decision rights; whether a layer only passes things along", "Decisions that pass through a layer without being changed."],
  ["Where does work wait for someone?",
    "Handoffs and bottlenecks", "The same name or role mentioned by several people."],
  ["If you were out for a month, what would stop?",
    "Hidden, single-person knowledge", "Work that lives in one head or one spreadsheet."],
  ["What does your team do for the add-on today, or for the platform?",
    "Capacity to absorb; work that's already shared", "Informal arrangements no org chart shows."],
  ["Who answers when a laptop breaks?",
    "The help-desk gap in scenario B", "An outsourced vendor, a person inside another job, or no one."],
  ["Do your customers buy the other company's product today? From whom?",
    "Whether cross-selling reaches the same buyer", "Different buyers inside the same account."],
];

const HYPOTHESES: [string, string][] = [
  ["The department-leader layer is compressed: it adds span, not a distinct level of work.",
    "Department leaders own work two or more years out that no one below them owns."],
  ["Platform teams can absorb the add-on's back office without hiring.",
    "Receiving teams already run over capacity: backlogs, overtime, work dropped every week."],
  ["Someone at the platform already takes help-desk calls.",
    `Support sits nowhere. Then the add-on help desk stays, and scenario B drops by ${fmtM(IT_LIGHT)}.`],
  ["The specialists B keeps can teach the device business.",
    "Their knowledge is undocumented habit that one person holds and can't explain."],
  ["Cross-selling needs joint account calls, not retraining.",
    "The two products are bought by different people who never meet the other seller."],
];

export default function Interviews() {
  const n = method.names;
  return (
    <div className="wrap">
      <section className="method-hero">
        <p><a href="/playbook/">The playbook</a> · phase 5</p>
        <h1>Integration interview guide</h1>
        <p className="lede">
          Thirty conversations, each 45 minutes, across <Co>{n.platform}</Co> and <Co>{n.addon}</Co>. They test what the data can only
          suggest, before any role is cut.
        </p>
      </section>

      <section className="case-full">
        <h2>What the interviews decide</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          Every hypothesis comes from the case and states, in advance, what answer would disprove it. If interviews disprove one, the
          recommendation changes.
        </p>
        <table className="assumptions">
          <thead><tr><th scope="col">Hypothesis</th><th scope="col">What would disprove it</th></tr></thead>
          <tbody>{HYPOTHESES.map(([h, d]) => <tr key={h}><th scope="row" style={{ width: "45%" }}>{h}</th><td>{d}</td></tr>)}</tbody>
        </table>
      </section>

      <section className="case-full">
        <h2>Who to talk to</h2>
        <table className="assumptions">
          <thead><tr><th scope="col">Group</th><th scope="col">How many</th><th scope="col">What we need from them</th></tr></thead>
          <tbody>{SAMPLE.map(([g, k, w]) => <tr key={g}><th scope="row">{g}</th><td>{k}</td><td>{w}</td></tr>)}</tbody>
        </table>
      </section>

      <section className="case-full">
        <h2>The 45 minutes</h2>
        <ol className="protocol">
          {PROTOCOL.map(([t, h, d]) => <li key={h}><span className="protocol-t">{t}</span><b>{h}</b><span>{d}</span></li>)}
        </ol>
      </section>

      <section className="case-full">
        <h2>Questions, and what each one tests</h2>
        <table className="assumptions">
          <thead><tr><th scope="col">Question</th><th scope="col">What it tests</th><th scope="col">Listen for</th></tr></thead>
          <tbody>{QUESTIONS.map(([q, t, l]) => <tr key={q}><th scope="row" style={{ width: "40%" }}>&ldquo;{q}&rdquo;</th><td>{t}</td><td>{l}</td></tr>)}</tbody>
        </table>
      </section>

      <section className="case-full">
        <div className="case-cols">
          <div>
            <h2>How much each answer counts</h2>
            <ul className="tight">
              <li><b>A: seen.</b> Shown in documents or data, or observed in the work itself.</li>
              <li><b>B: corroborated.</b> Said independently by two or more people in different roles.</li>
              <li><b>C: one account.</b> One person&apos;s view. It becomes a question for the next interview, never a finding.</li>
            </ul>
            <p>Only A and B evidence can change the recommendation.</p>
            <h2 style={{ marginTop: "2.5rem" }}>What comes out</h2>
            <ul className="tight">
              <li>A handoff map: who passes what to whom, and where it waits.</li>
              <li>Decision-rights gaps: decisions with no owner, or with two.</li>
              <li>An issue and risk log, each item graded A, B or C.</li>
              <li>Quotes by theme, never attributed to a name.</li>
            </ul>
          </div>
          <div>
            <div className="why"><b>Ground rules</b>Interviews inform the design of roles, not judgments of people. No one is asked to
              assess a colleague. Nothing is recorded without consent. Decisions about individuals go through HR and legal, separately
              from this work.</div>
            <p className="origin"><b>Where this comes from</b>More than 6,000 interpreting sessions in surgical, psychiatric and legal
              settings. Two habits carry over directly: hear someone&apos;s normal before reading anything into a change, and play back
              what you heard until they say it&apos;s right.</p>
          </div>
        </div>
      </section>
    </div>
  );
}
