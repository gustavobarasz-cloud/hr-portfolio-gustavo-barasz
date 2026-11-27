// Scenario modeler engine. Pure functions, no React: the page and the test script both use it.
// It recomputes everything the Python model computes for a scenario, for any mix of lever settings.
// scripts/test-modeler.ts checks that presets A, B and C reproduce the Python results exactly.

export type Option = {
  setting: string; text: string; positions: number; filled: number; hrRemoved: number;
  runRate: number; severance: number; roles: string;
};
export type Lever = { lever: string; company: string; what: string; options: Option[] };
export type ModelerData = {
  levers: Lever[];
  retention: { counts: number[]; ranking: { award: number; removedAt: number | null }[]; leadershipOrder: string[] };
  presets: { id: string; settings: Record<string, string>; retentionCount: number }[];
  spans: Record<string, { deptLeader: number[]; functionHead: number[] }>;
  otherX: number; ramp: number[]; addonEbitda: number; combinedFilled: number; hrFamily: number;
};
export type Settings = Record<string, string>;

export type Result = {
  positions: number; addonPositions: number; platformPositions: number; filled: number;
  runRate: number; pctTarget: number; severance: number; retention: number; other: number;
  oneTime: number; oneTimeX: number | null; payback: number | null; year1: number;
  ebitdaRunRate: number; multiple: number; deptLeaderSpan: number[]; functionHeadSpan: number[];
  hrPer100: number; salesCut: boolean; ceoCut: boolean;
};

export function optionOf(lever: Lever, setting: string): Option {
  const o = lever.options.find((x) => x.setting === setting);
  if (!o) throw new Error(`No setting ${setting} for ${lever.lever}`);
  return o;
}

/** Retention pool: the top `count` key people still employed after the Leadership lever. */
export function retentionPool(d: ModelerData, leadershipSetting: string, count: number): number {
  const level = d.retention.leadershipOrder.indexOf(leadershipSetting);
  const kept = d.retention.ranking.filter((r) => r.removedAt === null || r.removedAt > level);
  return kept.slice(0, count).reduce((s, r) => s + r.award, 0);
}

/** Years until cumulative savings cover the one-time cost, with savings ramping up over three years. */
export function payback(oneTime: number, runRate: number, ramp: number[]): number | null {
  if (runRate <= 0) return null;
  let cum = 0;
  const rates = [...ramp, ...Array(7).fill(1)];
  for (let y = 0; y < rates.length; y++) {
    const yr = rates[y] * runRate;
    if (cum + yr >= oneTime) return y + (oneTime - cum) / yr;
    cum += yr;
  }
  return null;
}

export function compute(d: ModelerData, settings: Settings, retentionCount: number,
  deal: { target: number; price: number; combinedEbitda: number }): Result {
  let positions = 0, addonPositions = 0, platformPositions = 0, filled = 0, runRate = 0, severance = 0, hr = 0;
  for (const l of d.levers) {
    const o = optionOf(l, settings[l.lever]);
    positions += o.positions; filled += o.filled; runRate += o.runRate; severance += o.severance; hr += o.hrRemoved;
    if (l.company === "Platform") platformPositions += o.positions; else addonPositions += o.positions;
  }
  const retention = retentionPool(d, settings["Leadership"], retentionCount);
  const other = d.otherX * runRate;
  const oneTime = severance + retention + other;
  const spans = d.spans[settings["Platform layers"]];
  return {
    positions, addonPositions, platformPositions, filled, runRate,
    pctTarget: runRate / deal.target, severance, retention, other, oneTime,
    oneTimeX: runRate > 0 ? oneTime / runRate : null,
    payback: payback(oneTime, runRate, d.ramp), year1: runRate * d.ramp[0],
    ebitdaRunRate: deal.combinedEbitda + runRate,
    multiple: deal.price / (d.addonEbitda + runRate),
    deptLeaderSpan: spans.deptLeader, functionHeadSpan: spans.functionHead,
    hrPer100: ((d.hrFamily - hr) / (d.combinedFilled - filled)) * 100,
    salesCut: settings["Sales coverage"] !== "Off", ceoCut: settings["Leadership"] === "Full",
  };
}

/** Which preset (if any) the current settings match exactly. */
export function matchPreset(d: ModelerData, settings: Settings, retentionCount: number): string | null {
  const p = d.presets.find((p) => p.retentionCount === retentionCount &&
    d.levers.every((l) => p.settings[l.lever] === settings[l.lever]));
  return p ? p.id : null;
}
