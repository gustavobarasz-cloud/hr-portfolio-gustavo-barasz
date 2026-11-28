import type { Metadata } from "next";
import c from "@/data/case.json";
import method from "@/data/method.json";
import { fmtM } from "@/lib/format";

export const metadata: Metadata = { title: "The playbook" };

type Phase = {
  n: number; title: string; question: string; produce: string[]; checks: string[];
  links: { href: string; label: string }[]; origin: string;
};

export default function Playbook() {
  const B = c.scenarios.find((s) => s.id === "B")!;
  const PHASES: Phase[] = [
    {
      n: 1, title: "Baseline the organization", question: "Who does the work, in which jobs, at what cost?",
      produce: ["A roster of positions, not people, so vacancies and structure both show",
        "A job architecture mapped to standard occupations, each mapping rated for confidence",
        "Market-anchored pay by level, and the layers and spans of the reporting tree"],
      checks: ["One top position, no reporting loops, every manager exists",
        "Spans recounted a second way and reconciled to the total",
        "Every job mapped, with the low-confidence mappings listed"],
      links: [{ href: "/method/", label: "How it was built, steps 1–4" }],
      origin: "Fund accounting: nothing gets built on a number until it reconciles to its source.",
    },
    {
      n: 2, title: "Connect the workforce to the P&L", question: "What does the workforce cost, and what does the business earn?",
      produce: ["A baseline P&L for each company from public peers' 10-K filings",
        "People cost as a share of the cost base",
        "The deal math: price, multiple and the synergy target the plan must reach"],
      checks: ["Each filing ties: revenue minus cost of revenue equals gross profit",
        "One-off items taken out before ratios are used (one peer's litigation recovery, for example)"],
      links: [{ href: "/method/", label: "How it was built, steps 6–8" }],
      origin: "An M.S. in Accountancy and four years reading fund financials: labor is a line on a P&L before it's a headcount.",
    },
    {
      n: 3, title: "Diagnose", question: "Where is the organization built differently from the work?",
      produce: ["A duplication map: what the deal buys versus work the buyer already does",
        "Spans and layers against published ranges",
        "Skills and knowledge profiles by occupation (O*NET)",
        "Findings written as hypotheses, each with what would disprove it"],
      checks: ["Every finding names its evidence and its limit",
        "What the data can't show goes to the interview guide"],
      links: [{ href: "/case/#buys", label: "The duplication map" }, { href: "/case/#layers", label: "The layer test" }],
      origin: "A long-running personal study of adult development (Kegan, Cook-Greuter, Rooke and Torbert). It asks of a person what org design asks of a layer: does each level add a distinct kind of work?",
    },
    {
      n: 4, title: "Design and size the options", question: "Which options reach the goal, at what cost and risk?",
      produce: ["Levers whose settings are named lists of roles, never percentages",
        "Scenarios as combinations of settings, with one-time costs, payback and ramp",
        "A scenario modeler that lets anyone change the levers and see the effects"],
      checks: ["Each scenario recomputed from its list of positions",
        "One-time costs tested against published ranges",
        "The modeler reproduces the model's scenarios on every build"],
      links: [{ href: "/case/#scenarios", label: "Scenarios A, B, C" }, { href: "/case/#modeler", label: "The scenario modeler" },
        { href: "/downloads/Workforce_Integration_Model.xlsx", label: "The Excel model" }],
      origin: "Software built with AI and tested like accounting work: the tool is checked against the model it came from on every build.",
    },
    {
      n: 5, title: "Plan the people side", question: "What does the change ask of people, and how will we know it worked?",
      produce: ["An interview program that tests the diagnosis before anything is cut",
        "A change impact map: who is affected, and how much",
        "Learning tracks, each with a safe-to-fail pilot",
        "Day-1 checks"],
      checks: ["Pilot measures and the result that would disprove them, written before the pilot starts",
        "Learning tracked on Kirkpatrick's four levels",
        "Day 1: every person has exactly one manager, the roster reconciles to payroll, and affected people hear before the general announcement"],
      links: [{ href: "/playbook/interviews/", label: "The interview guide" }, { href: "/case/#people", label: "Change impact and learning" },
        { href: "/playbook/methods/", label: "Prosci's 3-Phase Process and ADKAR®, applied" }],
      origin: "More than 6,000 interpreting sessions in surgical, psychiatric and legal settings: hearing what people mean under pressure, and playing it back accurately.",
    },
  ];
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>The playbook</h1>
        <p className="lede">
          A five-phase method for organization design in an acquisition, from the first roster to Day 1. The case applies it to one
          deal, where scenario B reaches {fmtM(B.runRate)} of the {fmtM(c.target)} target. The method is meant to be reused.
        </p>
        <p><a href="/playbook/methods/">Methods toolkit: Prosci, ADKAR® and the other named methods, mapped to the case</a></p>
        <ul className="principles">
          <li><b>Positions, not people.</b> Design the structure before anyone&apos;s name is in it.</li>
          <li><b>Every number traceable.</b> Each one ties to a source, and each assumption is labeled where it&apos;s used.</li>
          <li><b>Findings are hypotheses.</b> Data points the way; interviews and pilots decide.</li>
          <li><b>Protect what the deal buys.</b> Savings never come from the capability the price paid for.</li>
        </ul>
      </section>

      {PHASES.map((p) => (
        <section className="phase" key={p.n} aria-labelledby={`ph-${p.n}`}>
          <div className="phase-head">
            <span className="step-number" aria-hidden="true">{p.n}</span>
            <h2 id={`ph-${p.n}`}>{p.title}</h2>
            <p className="phase-q">{p.question}</p>
          </div>
          <div className="phase-body">
            <div>
              <h3>What it produces</h3>
              <ul>{p.produce.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
            <div>
              <h3>How it&apos;s checked</h3>
              <ul>{p.checks.map((x) => <li key={x}>{x}</li>)}</ul>
            </div>
            <div className="phase-side">
              <h3>In the case</h3>
              <ul className="links">{p.links.map((l) => <li key={l.href}><a href={l.href}>{l.label}</a></li>)}</ul>
              <p className="origin"><b>Where this comes from</b>{p.origin}</p>
            </div>
          </div>
        </section>
      ))}

      <section className="case-full">
        <p className="muted" style={{ maxWidth: "var(--measure)" }}>
          Built on public data: {method.sources.map((s) => s.name).join(", ")}. Frameworks are credited where they&apos;re used,
          with full references in the case&apos;s assumptions table.
        </p>
      </section>
    </div>
  );
}
