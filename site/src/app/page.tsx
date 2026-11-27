import data from "@/data/method.json";
import { fmtM } from "@/lib/format";

export default function Home() {
  const n = data.names;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Two companies, one organization.</h1>
        <p className="lede">
          {n.sponsor} has just bought {n.addon} to bolt onto {n.platform}. The deal only pays off if the combined
          organization finds {fmtM(data.deal.synergy)} a year in savings without breaking what it bought. This case works out where.
        </p>
        <p className="muted">
          A workforce analytics and organization design case by Gustavo Barasz, built from public data. The findings and
          recommendation are in progress; the data foundation is complete.
        </p>
        <p><a href="/method/">See how it was built, step by step</a></p>
      </section>
    </div>
  );
}
