import data from "@/data/method.json";
import { fmtM } from "@/lib/format";
import Co from "@/components/Co";

export default function Home() {
  const n = data.names;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Two companies, one organization.</h1>
        <p className="lede">
          <Co>{n.sponsor}</Co> has just bought <Co>{n.addon}</Co> to bolt onto <Co>{n.platform}</Co>. The deal only pays off if the combined
          organization finds {fmtM(data.deal.synergy)} a year in savings without breaking what it bought. This case works out where.
        </p>
        <p className="muted">
          A workforce analytics and organization design case by Gustavo Barasz, built from public data.
        </p>
        <p><a href="/case/">Read the case and the recommendation</a></p>
        <p><a href="/case/#modeler">Try the scenario modeler</a></p>
        <p><a href="/playbook/">See the playbook the case follows</a></p>
        <p><a href="/deck/">Flip through the executive deck</a></p>
        <p><a href="/about/">About me, and how I work with AI</a></p>
        <p><a href="/method/">See how it was built, step by step</a></p>
      </section>
    </div>
  );
}
