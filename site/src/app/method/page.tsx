import type { Metadata } from "next";
import type { ReactNode } from "react";
import data from "@/data/method.json";
import InView from "@/components/InView";
import Funnel from "@/components/charts/Funnel";
import Layers from "@/components/charts/Layers";
import Crosswalk from "@/components/charts/Crosswalk";
import PayFix from "@/components/charts/PayFix";
import AddonFamilies from "@/components/charts/AddonFamilies";
import PeerStrips from "@/components/charts/PeerStrips";
import Waterfall from "@/components/charts/Waterfall";
import DealMath from "@/components/charts/DealMath";
import { fmtInt, fmtM, fmtPct, fmtX } from "@/lib/format";
import Co from "@/components/Co";

export const metadata: Metadata = { title: "How it was built" };

function Step({ n, title, children, visual, vizTitle, vizSub }: {
  n: number; title: string; children: ReactNode; visual: ReactNode; vizTitle: string; vizSub?: string;
}) {
  return (
    <section className="step" aria-labelledby={`step-${n}`}>
      <div className="step-text">
        <span className="step-number" aria-hidden="true">{n}</span>
        <h2 id={`step-${n}`}>{title}</h2>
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

export default function MethodPage() {
  const d = data;
  const n = d.names;
  const dept = d.layers.find((l) => l.layer === 3)!;
  const pf = d.payfix;
  const deptPay = pf.levels.find((l) => l.level === "Department leaders")!;
  const plat = d.pnl.platform, add = d.pnl.addon;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>How this case was built</h1>
        <p className="lede">
          Every number in the case traces back to public data. This page follows that path in nine steps, from raw
          files to the purchase price, and shows what changed at each one and why.
        </p>
        <div className="sources">
          {d.sources.map((s) => (
            <div className="source" key={s.name}><b>{s.name}</b><span>{s.what}. {s.license}.</span></div>
          ))}
        </div>
      </section>

      <Step n={1} title="Start from positions, not people" vizTitle="From raw records to priced positions"
        visual={<Funnel rows={d.funnel} />}>
        <p>
          <Co>{n.platform}</Co> is built from <a href="https://github.com/harryahlas/hrsample">hrsample</a>, a public-domain
          sample HR database with a real reporting tree. The unit of analysis is the position, the funded seat, rather
          than the person sitting in it.
        </p>
        <div className="why"><b>Why it matters</b>Counting people would make the {fmtInt(d.funnel[0].value - d.funnel[1].value)} vacant seats disappear, yet each one is budget the company has already decided to spend.</div>
        <div className="interview"><b>In one line</b>&ldquo;I analyzed positions, not headcount, so vacancies stayed visible and priced.&rdquo;</div>
      </Step>

      <Step n={2} title="Read the org chart" vizTitle={`${n.platform}: five layers`} vizSub="Bar width is positions; the column on the right is the median number of direct reports per manager"
        visual={<Layers layers={d.layers} focus={3} />}>
        <p>
          Walking each position up its reporting line to the CEO gives its layer. Counting the positions that report to
          it gives its span of control.
        </p>
        <p>
          One layer stands out. The {dept.positions} department leaders have a median of {dept.medianSpan} direct reports, and
          those reports are managers themselves. A layer that manages so few people usually adds cost and a handoff rather
          than capacity.
        </p>
        <div className="why"><b>Hypothesis, not a finding yet</b>Narrow spans can be right for complex or high-risk work. The next question is what these leaders actually do.</div>
      </Step>

      <Step n={3} title="Translate titles into government job codes" vizTitle={`${fmtInt(d.crosswalk.combinations)} title-and-function pairs, each mapped to a SOC code`}
        visual={<Crosswalk confidence={d.crosswalk.confidence} examples={d.crosswalk.examples} />}>
        <p>
          &ldquo;Regional Leader&rdquo; means nothing to outside data. Each company title is mapped to a U.S. Standard
          Occupational Classification (SOC) code. That code unlocks market pay from the Bureau of Labor Statistics and
          skill requirements from O*NET, and it lines both companies up in one job architecture.
        </p>
        <p>
          Every mapping carries a confidence rating and a one-line reason, so the judgment calls are visible rather than
          buried.
        </p>
        <div className="interview"><b>A subtle point</b>A job code with &ldquo;Manager&rdquo; in its name doesn&apos;t make someone a people manager. Here, a manager is anyone with direct reports.</div>
      </Step>

      <Step n={4} title="Fix the pay" vizTitle="Median pay by level, sample vs market" vizSub="May 2025 dollars"
        visual={<PayFix levels={pf.levels} />}>
        <p>
          The first pass inflated the sample&apos;s 2018 salaries to 2025 with the BLS Employment Cost Index
          (a factor of {pf.ecifactor.toFixed(2)}). That exposed two problems.
        </p>
        <p>
          Department leaders came out at a median of ${Math.round(deptPay.samplePay / 1000)}K, several times the market,
          with leaders taking {fmtPct(pf.leaderShareSample)} of payroll. And {pf.missingSalaries} people had no salary at all.
        </p>
        <p>
          So every position is priced at the BLS May 2025 wage for its occupation in the platform&apos;s industry, at the
          median for professionals and team leaders, the 75th percentile for department leaders and the 90th for function
          heads. The sample only decides who earns more than whom within a job. Leaders now take {fmtPct(pf.leaderShareMarket)} of
          a {fmtM(pf.payrollMarket / 1e6)} payroll.
        </p>
        <div className="why"><b>Why it matters</b>With the sample&apos;s pay, removing a layer would have shown savings that don&apos;t exist.</div>
      </Step>

      <Step n={5} title={`Build ${n.addon} from the outside in`} vizTitle={`${n.addon}: ${d.addon.positions} positions by job family`}
        visual={<AddonFamilies families={d.addon.families} platformName={n.platform} />}>
        <p>
          Before a deal closes, the buyer rarely has the target&apos;s HR data. So the add-on is built the way diligence teams
          do it: from the outside in. Its {d.addon.positions} positions follow the real occupation mix BLS publishes for computer
          equipment manufacturing ({d.addon.occupations} occupations), paid at that industry&apos;s wages.
        </p>
        <p>
          {d.addon.overlapPositions} of its positions sit in job families <Co>{n.platform}</Co> already has. That&apos;s where duplication can
          be. The other {d.addon.newCapabilityPositions} are capabilities the buyer lacks, which is what it paid for.
        </p>
        <div className="why"><b>Stated plainly</b>The add-on&apos;s reporting lines come from written rules, so its spans are never presented as findings. On Day 1 the estimate is replaced with real HR data.</div>
      </Step>

      <Step n={6} title="Benchmark against ten public companies" vizTitle="Five peers per company, from their latest 10-K filings"
        visual={<PeerStrips peers={d.peers.rows} medians={d.peers.medians} names={n} />}>
        <p>
          Neither company is real, so their financials come from real ones. Five U.S.-listed software and services firms
          stand in for <Co>{n.platform}</Co>, and five computer hardware makers for <Co>{n.addon}</Co>. Each filing was checked line by line:
          revenue minus costs had to equal the reported profit.
        </p>
        <p>
          One-time items were taken out so every peer is measured the same way. Rimini Street&apos;s 2025 profit, for example,
          included a $31.4M litigation recovery. The median of each group is what carries forward, so one unusual company
          can&apos;t drive the result.
        </p>
        <div className="interview"><b>In one line</b>&ldquo;Ratios transfer between companies; dollars don&apos;t. So I used each peer group&apos;s median ratios, not their totals.&rdquo;</div>
      </Step>

      <Step n={7} title="From peer medians to a P&L" vizTitle="Revenue to EBITDA, $M per year"
        visual={<Waterfall platform={plat} addon={add} names={n} />}>
        <p>
          Revenue is headcount times the peers&apos; median revenue per employee. Each cost line is revenue times the peers&apos;
          median ratio.
        </p>
        <p>
          People cost is built the other way, bottom-up: every position&apos;s market pay plus 42% for benefits, the private-industry
          average BLS reports. If that ever exceeded total costs, the model would be wrong. It doesn&apos;t: people are {fmtPct(plat.peopleShareOfCost)} of
          {" "}<Co>{n.platform}</Co>&apos;s costs and {fmtPct(add.peopleShareOfCost)} of <Co>{n.addon}</Co>&apos;s, which fits a services business and a hardware maker.
        </p>
      </Step>

      <Step n={8} title="The deal math" vizTitle="What Nebuchadnezzar pays, and for what"
        visual={<DealMath deal={d.deal} addonEbitda={add.ebitda} addonRevenue={add.revenue} />}>
        <p>
          The price uses the same median logic: the hardware peers&apos; median enterprise value is {fmtX(d.deal.evToRevenue, 2)} their
          revenue. A takeover premium in the middle of the usual range brings it to {fmtM(d.deal.price)}.
        </p>
        <p>
          That&apos;s about {Math.round(d.deal.multipleBefore)} times today&apos;s EBITDA, which nobody pays on purpose. Once the
          {" "}{fmtM(d.deal.synergy)} savings target lands, it&apos;s about {Math.round(d.deal.multipleAfter)} times, a normal price.
        </p>
        <div className="why"><b>The point of the case</b>The deal only works if the integration delivers the savings, which is why the org design matters to the fund.</div>
      </Step>

      <Step n={9} title="Check everything twice" vizTitle="Automated checks on every run"
        visual={
          <div>
            <p className="bignum">{d.checks.passed} of {d.checks.total}</p>
            <p className="viz-sub" style={{ marginTop: "0.5rem" }}>checks pass, and two full runs produce identical files</p>
            <ul className="small" style={{ paddingLeft: "1.1rem", margin: "1rem 0 0" }}>
              <li>Spans recounted a second way; every manager exists; no reporting loops</li>
              <li>Pay recomputes from market point × relative pay</li>
              <li>Add-on mix within one position of the BLS shares</li>
              <li>Every peer&apos;s filing reconciles to within $0.1M</li>
              <li>People cost below each company&apos;s total cost base</li>
            </ul>
          </div>
        }>
        <p>
          Each script ends by recomputing its key numbers a different way. If any check fails, the run stops. The code, the
          data sources and an AI-use log are public on <a href="https://github.com/gustavobarasz-cloud/hr-portfolio-gustavo-barasz">GitHub</a>.
        </p>
        <div className="interview"><b>In one line</b>&ldquo;I don&apos;t trust a number until it&apos;s been computed two different ways.&rdquo;</div>
      </Step>
    </div>
  );
}
