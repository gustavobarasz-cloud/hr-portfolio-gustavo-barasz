"use client";
import { useMemo, useState } from "react";
import { compute, matchPreset, optionOf, type ModelerData, type Settings } from "@/lib/modeler";
import { fmtM, fmtPct, fmtX } from "@/lib/format";

type Props = {
  data: ModelerData; target: number; price: number; combinedEbitda: number; addonPositions: number;
  recommended: string; scenarioNames: Record<string, string>;
};

const SCALE_MAX = 26; // $M: fixed scale so the bar never jumps when levers change

export default function ScenarioModeler({ data, target, price, combinedEbitda, addonPositions, recommended, scenarioNames }: Props) {
  const start = data.presets.find((p) => p.id === recommended)!;
  const [settings, setSettings] = useState<Settings>({ ...start.settings });
  const [retCount, setRetCount] = useState(start.retentionCount);
  const r = useMemo(() => compute(data, settings, retCount, { target, price, combinedEbitda }),
    [data, settings, retCount, target, price, combinedEbitda]);
  const preset = matchPreset(data, settings, retCount);

  const platformSaving = optionOf(data.levers.find((l) => l.company === "Platform")!, settings["Platform layers"]).runRate;
  const addonSaving = r.runRate - platformSaving;
  const pctW = (v: number) => `${Math.min(v / SCALE_MAX, 1) * 100}%`;
  const addonShare = r.addonPositions / addonPositions;

  const flags: string[] = [];
  if (r.pctTarget < 0.9) flags.push(`Short of the target by ${fmtM(target - r.runRate)}. The price is ${fmtX(r.multiple, 0)} the add-on's earnings plus savings.`);
  if (r.salesCut) flags.push("Cuts sellers the cross-sell plan depends on: revenue risk.");
  if (r.ceoCut) flags.push("Removes the add-on's CEO: customer and key-talent continuity risk.");
  if (addonShare > 0.2) flags.push(`Removes ${fmtPct(addonShare)} of the company the fund just bought.`);
  if (settings["Platform layers"] !== "Off") flags.push(`Platform function heads keep ${r.functionHeadSpan[0]}–${r.functionHeadSpan[1]} direct reports after the merge.`);
  if (r.pctTarget > 1.5) flags.push("Far past the target: deep cuts this early often come back as attrition.");

  const applyPreset = (id: string) => {
    const p = data.presets.find((x) => x.id === id)!;
    setSettings({ ...p.settings });
    setRetCount(p.retentionCount);
  };

  return (
    <div className="modeler">
      <div className="modeler-levers">
        <fieldset className="presets">
          <legend>Start from a scenario</legend>
          <div className="seg">
            {data.presets.map((p) => (
              <button key={p.id} type="button" aria-pressed={preset === p.id} onClick={() => applyPreset(p.id)}
                title={scenarioNames[p.id]}>
                {p.id}{p.id === recommended ? " (recommended)" : ""}
              </button>
            ))}
          </div>
          <p className="preset-state" aria-live="polite">
            {preset ? `Scenario ${preset}: ${scenarioNames[preset]}` : "Your own scenario"}
          </p>
        </fieldset>

        {data.levers.map((l) => {
          const o = optionOf(l, settings[l.lever]);
          const name = `lever-${l.lever.replace(/\W+/g, "-")}`;
          return (
            <fieldset className="lever" key={l.lever}>
              <legend>
                <span className={`co-dot ${l.company === "Platform" ? "plat" : "add"}`} aria-hidden="true" />
                {l.lever}<span className="lever-co">{l.company === "Platform" ? "Platform" : "Add-on"}</span>
              </legend>
              <p className="lever-what">{l.what}</p>
              <div className="seg" role="radiogroup" aria-label={`${l.lever} setting`}>
                {l.options.map((op) => (
                  <label key={op.setting} className={settings[l.lever] === op.setting ? "on" : undefined}>
                    <input type="radio" name={name} value={op.setting} checked={settings[l.lever] === op.setting}
                      onChange={() => setSettings((s) => ({ ...s, [l.lever]: op.setting }))} />
                    {op.setting}
                  </label>
                ))}
              </div>
              <div className="lever-now">
                <p>{o.text}</p>
                <p className="lever-num">{o.positions > 0 ? `${fmtM(o.runRate)} · ${o.positions} roles` : "No change"}</p>
              </div>
              {o.roles && (
                <details className="numbers">
                  <summary>Which roles</summary>
                  <ul className="roles">{o.roles.split("; ").map((x) => <li key={x}>{x}</li>)}</ul>
                </details>
              )}
            </fieldset>
          );
        })}

        <fieldset className="lever">
          <legend>Retention awards</legend>
          <p className="lever-what">Key add-on people paid to stay through the integration (40% of base, WTW)</p>
          <div className="seg" role="radiogroup" aria-label="Number of people with retention awards">
            {data.retention.counts.map((n) => (
              <label key={n} className={retCount === n ? "on" : undefined}>
                <input type="radio" name="retention" value={n} checked={retCount === n} onChange={() => setRetCount(n)} />
                {n} people
              </label>
            ))}
          </div>
          <div className="lever-now"><p>Engineering leaders, sales engineers and developers first.</p>
            <p className="lever-num">{fmtM(r.retention)}</p></div>
        </fieldset>

        <div className="modeler-mini" aria-hidden="true">
          <b>{fmtM(r.runRate)}</b> a year · {fmtPct(r.pctTarget)} of target · {r.positions} roles
        </div>
      </div>

      <div className="modeler-result" aria-live="polite">
        <p className="viz-title">Run-rate savings</p>
        <p className="bignum">{fmtM(r.runRate)}</p>
        <p className="result-sub">
          a year at full run rate · <b>{fmtPct(r.pctTarget)}</b> of the {fmtM(target)} target
        </p>
        <div className="meter" role="img"
          aria-label={`${fmtM(addonSaving)} from the add-on and ${fmtM(platformSaving)} from the platform, against a ${fmtM(target)} target`}>
          <div className="meter-track">
            <span className="meter-add" style={{ width: pctW(addonSaving) }} />
            {platformSaving > 0 && <span className="meter-plat" style={{ width: pctW(platformSaving) }} />}
          </div>
          <span className="meter-target" style={{ left: pctW(target) }}><span>Target</span></span>
        </div>
        <div className="legend">
          <span><i style={{ background: "var(--series-2)" }} />Add-on {fmtM(addonSaving)}</span>
          <span><i style={{ background: "var(--series-1)" }} />Platform {fmtM(platformSaving)}</span>
        </div>

        <dl className="result-list">
          <div><dt>Roles removed</dt><dd>{r.positions} <span>({r.addonPositions} add-on, {r.platformPositions} platform)</span></dd></div>
          <div><dt>Share of the add-on</dt><dd>{fmtPct(addonShare)}</dd></div>
          <div><dt>One-time cost</dt><dd>{fmtM(r.oneTime)}</dd></div>
          <div><dt>Payback</dt><dd>{r.payback === null ? "None" : `${r.payback.toFixed(1)} years`}</dd></div>
          <div><dt>Year-1 savings</dt><dd>{fmtM(r.year1)}</dd></div>
          <div><dt>Price ÷ (add-on EBITDA + savings)</dt><dd>{fmtX(r.multiple)}</dd></div>
          <div><dt>Department-leader spans</dt><dd>{r.deptLeaderSpan[0] === r.deptLeaderSpan[1] ? r.deptLeaderSpan[0] : `${r.deptLeaderSpan[0]}–${r.deptLeaderSpan[1]}`}</dd></div>
          <div><dt>HR staff per 100 employees</dt><dd>{r.hrPer100.toFixed(1)}</dd></div>
        </dl>

        {flags.length > 0 ? (
          <ul className="flags" aria-label="Things to watch">
            {flags.map((f) => <li key={f}><WatchIcon />{f}</li>)}
          </ul>
        ) : (
          <p className="flags-none">Within reach of the target without cutting capability, sellers or the CEO.</p>
        )}
      </div>
    </div>
  );
}

function WatchIcon() {
  return (
    <svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true" className="watch">
      <circle cx="7" cy="7" r="6.25" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M7 3.6v4.2" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" />
      <circle cx="7" cy="10.2" r="0.95" fill="currentColor" />
    </svg>
  );
}
