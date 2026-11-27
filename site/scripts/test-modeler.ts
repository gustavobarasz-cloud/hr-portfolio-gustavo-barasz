// Checks that the browser's scenario modeler reproduces the Python model for presets A, B and C.
// Run: npm run test:modeler (Node 22+, which can run TypeScript directly).
import { readFileSync } from "node:fs";
import { compute, matchPreset, type ModelerData } from "../src/lib/modeler.ts";

const c = JSON.parse(readFileSync(new URL("../src/data/case.json", import.meta.url), "utf8"));
const d: ModelerData = c.modeler;
const deal = { target: c.target, price: c.price, combinedEbitda: c.combinedEbitda };
const fields: [string, string, number][] = [
  ["positions", "positionsRemoved", 0], ["runRate", "runRate", 0.001], ["pctTarget", "pctTarget", 0.0001],
  ["severance", "severance", 0.001], ["retention", "retention", 0.001], ["other", "other", 0.001],
  ["oneTime", "oneTime", 0.001], ["oneTimeX", "oneTimeX", 0.001], ["payback", "payback", 0.001],
  ["ebitdaRunRate", "ebitdaRunRate", 0.001], ["multiple", "multiple", 0.01], ["hrPer100", "hrPer100", 0.01],
];
let fails = 0, n = 0;
for (const p of d.presets) {
  const r = compute(d, p.settings, p.retentionCount, deal) as unknown as Record<string, number>;
  const py = c.scenarios.find((s: { id: string }) => s.id === p.id);
  for (const [k, pk, tol] of fields) {
    n++;
    const ok = Math.abs(r[k] - py[pk]) <= tol;
    if (!ok) { fails++; console.log(`FAIL ${p.id} ${k}: browser ${r[k]} vs Python ${py[pk]}`); }
  }
  n++;
  if (matchPreset(d, p.settings, p.retentionCount) !== p.id) { fails++; console.log(`FAIL ${p.id}: preset not recognized`); }
}
console.log(`${n - fails}/${n} modeler checks passed`);
if (fails) process.exit(1);
