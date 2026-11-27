type Row = { group: string; company: string; positions: number; work: string; skills: string; manager: string; jobSecurity: string; what: string };

const LABEL: Record<string, string> = { L: "Low", M: "Medium", H: "High" };
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** Change impact assessment: one row per group, rated on four dimensions. Shade and word both carry the rating. */
export default function ImpactMap({ rows }: { rows: Row[] }) {
  const dims: [keyof Row, string][] = [["work", "Work"], ["skills", "Skills"], ["manager", "Manager"], ["jobSecurity", "Job security"]];
  return (
    <div className="impact-wrap">
      <table className="impact">
        <thead>
          <tr>
            <th scope="col">Group</th>
            <th scope="col" className="r">People</th>
            {dims.map(([, l]) => <th scope="col" key={l}>{l}</th>)}
          </tr>
        </thead>
        <tbody>
          {rows.map((r) => (
            <tr key={r.group}>
              <th scope="row">
                <span className={`co-dot ${r.company === "Platform" ? "plat" : "add"}`} aria-hidden="true" />
                {cap(r.group.replace(/^(Add-on|Platform): /, ""))}
                <span className="impact-what">{r.what}</span>
              </th>
              <td className="r num">{r.positions}</td>
              {dims.map(([k]) => {
                const v = r[k] as string;
                return <td key={k} className={`lvl lvl-${v}`}>{LABEL[v]}</td>;
              })}
            </tr>
          ))}
        </tbody>
      </table>
      <div className="legend">
        <span><i style={{ background: "var(--series-2)" }} />Tank &amp; Dozer</span>
        <span><i style={{ background: "var(--series-1)" }} />Switch &amp; Apoc</span>
      </div>
    </div>
  );
}
