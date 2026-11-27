import type { Metadata } from "next";
import method from "@/data/method.json";

export const metadata: Metadata = { title: "About" };

const REPO = "https://github.com/gustavobarasz-cloud/hr-portfolio-gustavo-barasz";

export default function About() {
  const checks = method.checks;
  return (
    <div className="wrap">
      <section className="method-hero">
        <h1>Gustavo Barasz</h1>
        <p className="lede">
          A fund accountant moving into organization and workforce consulting. The work I&apos;ve done best has always sat where
          process meets people, and this site is that work done on purpose.
        </p>
        <p><a href="https://www.linkedin.com/in/gustavo-barasz-b9b47a11b">LinkedIn</a> · <a href={REPO}>The code and data on GitHub</a></p>
      </section>

      <section className="case-full">
        <div className="case-cols">
          <div>
            <h2>Where I am now</h2>
            <p>
              Fund Accountant at Alter Domus in Chicago since November 2022, working as a consulting resource to a private equity and
              private debt client with more than $4 billion under management. Before that I was an accounting consultant with Robert
              Half at an insurer in the middle of a billing-system migration, a loan officer at a credit union (promoted from teller),
              and an independent Spanish interpreter. I&apos;m bilingual in English and Spanish, with an M.S. in Accountancy and a B.S.
              in Business.
            </p>
          </div>
          <div>
            <h2>The work that points here</h2>
            <ul className="tight">
              <li>Built an Excel masterfile linking 50+ files that cut a quarterly turnaround from about a week to two or three days.
                Reviewer checklists and documentation let multiple private debt teams adopt it.</li>
              <li>At the insurer, traced false payment defaults to unsettled card transactions on small-business accounts and put in a
                three-day resubmission policy. Defaults fell by about 80%.</li>
              <li>Turned a standoff between a CFO and a COO into a process question, with a structured report on billing examples,
                settlement timing and default logic.</li>
              <li>Trained a junior teammate into my prior fund responsibilities through structured sessions, shadowing and written
                reference documents.</li>
              <li>More than 6,000 interpreting sessions in surgical, psychiatric, palliative and legal settings.</li>
            </ul>
          </div>
        </div>
      </section>

      <section className="case-full" aria-labelledby="ai-h">
        <h2 id="ai-h">How I work with AI</h2>
        <p style={{ maxWidth: "var(--measure)" }}>
          This site, its model and its data pipeline were built with Claude over a long weekend. The speed came from AI. The
          reliability came from how the work was run.
        </p>
        <div className="ai-grid">
          <div>
            <h3>What I decide</h3>
            <ul className="tight">
              <li>The question, the scope, and which public data is allowed in.</li>
              <li>Judgment calls: the 8% synergy target, merging department leaders in pairs rather than removing the layer, dropping a
                dataset whose license didn&apos;t allow changes.</li>
              <li>What gets published, and what stays off a public page.</li>
            </ul>
          </div>
          <div>
            <h3>How the work is checked</h3>
            <ul className="tight">
              <li>{checks.total} automated checks recompute key numbers a second way on every rebuild. All {checks.passed} pass.</li>
              <li>The scenario modeler must reproduce the model&apos;s scenarios exactly before the site builds.</li>
              <li>Two full runs produce identical files.</li>
              <li>Every assumption is labeled where it&apos;s used, with its source.</li>
              <li>An <a href={`${REPO}/blob/main/docs/AI_USE_LOG.md`}>AI-use log</a> records what AI produced, how it was checked and what changed.</li>
            </ul>
          </div>
          <div>
            <h3>What checking caught in this build</h3>
            <ul className="tight">
              <li>Sample salaries ran five to eight times market for leaders, so pay was rebuilt from BLS market data.</li>
              <li>One peer&apos;s operating income included a one-off litigation recovery, so it was normalized out.</li>
              <li>An HR staffing figure didn&apos;t subtract roles merged away. Fixed, and now checked.</li>
              <li>Scenario B moved help-desk work to a team the platform doesn&apos;t appear to have. Flagged as an open question.</li>
            </ul>
          </div>
        </div>
        <p className="muted" style={{ maxWidth: "var(--measure)", marginTop: "1.5rem" }}>
          Outside this case I&apos;ve built and shipped other working tools with Claude: a study app on adult development and a
          communication-skills trainer with practice simulators. Both came out of a long-running personal interest in how people
          develop and how skills are learned, and that interest shapes the people side of the <a href="/playbook/">playbook</a>.
        </p>
      </section>
    </div>
  );
}
