import data from "@/data/method.json";
import c from "@/data/case.json";
import { fmtM, fmtPct } from "@/lib/format";
import Co from "@/components/Co";

export default function Home() {
  const n = data.names;
  const B = c.scenarios.find((s) => s.id === "B")!;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Two companies, one organization.</h1>
        <p className="lede">
          <Co>{n.sponsor}</Co> has just bought <Co>{n.addon}</Co> to bolt onto <Co>{n.platform}</Co>. The deal only pays off if the combined
          organization finds {fmtM(data.deal.synergy)} a year in savings without breaking what it bought. This case works out where.
        </p>
        <p className="muted">A workforce analytics and organization design case by Gustavo Barasz, built from public data.</p>
      </section>

      <section className="case-full">
        <h2>The answer in two minutes</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          Recommend scenario B: merge the duplicated support functions and fix the add-on&apos;s narrow management layer, but keep every
          seller and every device specialist. Test the layer change in one function before rolling it out.
        </p>
        <div className="kpis">
          <div className="kpi"><b>{fmtM(B.runRate)}</b><span>a year in savings, {fmtPct(B.pctTarget)} of the target</span></div>
          <div className="kpi"><b>{B.positionsRemoved}</b><span>filled positions removed, out of {c.modeler.combinedFilled.toLocaleString("en-US")} across both companies</span></div>
          <div className="kpi"><b>{B.payback.toFixed(1)} years</b><span>to pay back {fmtM(B.oneTime)} of one-time cost</span></div>
        </div>
        <h3>What this shows</h3>
        <ul className="principles">
          <li><b>Organization design.</b> Spans and layers, job matching across two companies, and three scenarios priced against a P&amp;L.</li>
          <li><b>People and change.</b> A change impact map, learning tracks, an ADKAR® assessment and a 30-interview program.</li>
          <li><b>Analytics you can check.</b> A Python pipeline with 53 checks, an open Excel model and a modeler you can try.</li>
        </ul>
      </section>

      <section className="case-full">
        <h2>Go deeper</h2>
        <p><a href="/case/">Read the case and the recommendation</a></p>
        <p><a href="/case/#modeler">Try the scenario modeler</a></p>
        <p><a href="/playbook/">See the playbook the case follows</a></p>
        <p><a href="/playbook/methods/">See the named methods, Prosci included</a></p>
        <p><a href="/deck/">Flip through the executive deck</a></p>
        <p><a href="/about/">About me, and how I work with AI</a></p>
        <p><a href="/method/">See how it was built, step by step</a></p>
      </section>
    </div>
  );
}
