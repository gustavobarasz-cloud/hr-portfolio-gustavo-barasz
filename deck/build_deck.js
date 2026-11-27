// Builds deck/Where_the_13.6M_comes_from.pptx from the site's data files, so every number matches the model.
// Run from the repo root: node deck/build_deck.js
const path = require("path");
const pptxgen = require("pptxgenjs");
const SKILL = process.env.PPTX_SKILL_DIR;
const { applyTheme } = require(path.join(SKILL, "scripts/apply_theme.js"));
const c = require("../site/src/data/case.json");
const m = require("../site/src/data/method.json");

const THEME = {
  name: "Analyst Paper", headFontFace: "Cambria", bodyFontFace: "Calibri",
  colors: { dk1: "15171C", lt1: "FFFFFF", dk2: "4A5263", lt2: "F7F8FA", accent1: "257DE0", accent2: "F47230",
    accent3: "17703F", accent4: "A8AFBD", accent5: "1757AC", accent6: "3B4352", hlink: "1757AC", folHlink: "1757AC" },
};
const HEX = { ink: "15171C", slate: "4A5263", rule: "D9DDE5", plat: "257DE0", add: "F47230", grey: "A8AFBD", paper: "F7F8FA",
  dark: "3B4352", mid: "C3CAD6", light: "EEF1F5", tint: "EEF4FC" };
const S = Object.fromEntries(c.scenarios.map((s) => [s.id, s]));
const A = S.A, B = S.B, C = S.C;
const M = (v, d = 1) => `$${v.toFixed(d)}M`;
const P = (v) => `${Math.round(v * 100)}%`;
const n = m.names;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.33 x 7.5 in
pres.author = "Gustavo Barasz";
pres.company = "Personal portfolio project";
pres.title = "Where the $13.6M comes from";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const CL = pres.SchemeColor;
const FOOT = "Personal portfolio project. Fictional companies; public data (hrsample, BLS, O*NET, SEC 10-Ks). Gustavo Barasz";

pres.defineSlideMaster({
  title: "Title dark", background: { color: HEX.ink },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.1, w: 11.5, h: 1.6, fontSize: 48, bold: false, color: CL.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.85, w: 11, h: 1.2, fontSize: 20, color: CL.accent4, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.8, y: 6.7, w: 11.5, h: 0.4, fontSize: 10, color: "A8AFBD", fontFace: "Calibri" } } },
  ],
});
pres.defineSlideMaster({
  title: "Content", background: { color: "FFFFFF" },
  margin: [0.5, 0.6, 0.7, 0.6],
  slideNumber: { x: 12.4, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: "4A5263", fontFace: "Calibri" },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.9, fontSize: 28, color: CL.text1, valign: "top", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 11.5, h: 0.3, fontSize: 9, color: "4A5263", fontFace: "Calibri", margin: 0 } } },
  ],
});

const box = (slide, text, o) => slide.addText(text, { isTextBox: true, margin: 0, fontSize: 14, color: CL.text1, valign: "top", ...o });
const stat = (slide, x, y, big, label, color = CL.text1, w = 3.6) => {
  box(slide, big, { x, y, w, h: 0.9, fontSize: 44, bold: true, color, fontFace: "Calibri" });
  box(slide, label, { x, y: y + 0.95, w, h: 0.8, fontSize: 13, color: CL.text2 });
};
const chartText = { catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", dataLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  catAxisLabelColor: HEX.ink, valAxisLabelColor: HEX.slate, dataLabelColor: HEX.ink, catAxisLabelFontSize: 12, valAxisLabelFontSize: 10, dataLabelFontSize: 11,
  legendFontSize: 11, valGridLine: { color: HEX.rule, size: 0.75 }, catGridLine: { style: "none" } };

// 1. Title -------------------------------------------------------------------------
pres.addSection({ title: "Answer" });
let s = pres.addSlide({ masterName: "Title dark", sectionTitle: "Answer" });
s.addText("Where the $13.6M comes from", { placeholder: "title" });
s.addText(`Integrating ${n.addon} into ${n.platform}: a workforce analytics and organization design case`, { placeholder: "body" });
s.addNotes("Personal portfolio project. The companies are fictional and named after the crew in The Matrix. Every number comes from public data and traces back to the model on GitHub.");

// 2. Executive summary --------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Answer" });
s.addText("Scenario B reaches the target without cutting what the fund bought", { placeholder: "title" });
stat(s, 0.6, 1.6, M(B.runRate), `a year at full run rate: ${P(B.pctTarget)} of the ${M(c.target)} target`, CL.accent2);
stat(s, 0.6, 3.35, String(B.positionsRemoved), `roles removed (${B.addonRemoved} add-on, ${B.platformRemoved} platform). No engineering, factory or sales roles.`);
stat(s, 0.6, 5.1, `${B.payback.toFixed(1)} years`, `payback on ${M(B.oneTime)} of one-time cost`);
box(s, [
  { text: "Recommendation", options: { bold: true, fontSize: 16, breakLine: true } },
  { text: "Integrate the add-on's back office, IT support, marketing and office support into the platform, and merge the platform's department leaders in pairs.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Two conditions before anything is cut", options: { bold: true, fontSize: 16, breakLine: true } },
  { text: "Test the department-leader layer in 30 interviews, then pilot one function for a quarter.", options: { bullet: true, breakLine: true } },
  { text: "Confirm who takes help-desk calls at the platform. If no one does, keep the add-on's help desk.", options: { bullet: true, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: `Scenario C saves ${M(C.runRate)}, but it cuts sellers and removes ${P(C.addonShare)} of the company just bought.`, options: { color: CL.text2 } },
], { x: 5.0, y: 1.6, w: 7.7, h: 5.0, fontSize: 16, paraSpaceAfter: 6 });
s.addNotes("Answer first. B gets to 103% of the synergy target from workforce changes alone, and it doesn't touch the 187 roles the fund paid for. The two conditions are what make it safe: the layer test and the help-desk question.");

// 3. The deal needs the savings -------------------------------------------------------
pres.addSection({ title: "The situation" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "The situation" });
s.addText("The price only works if the savings land", { placeholder: "title" });
stat(s, 0.6, 1.7, M(m.deal.price), `purchase price: peer EV/revenue ${m.deal.evToRevenue.toFixed(2)}x plus a ${P(m.deal.premium)} control premium`);
stat(s, 4.6, 1.7, M(m.pnl.addon.ebitda), "what the add-on earns today (EBITDA): a hardware maker near break-even");
stat(s, 8.6, 1.7, M(c.target), "synergy target: 8% of add-on revenue, the midpoint of L.E.K.'s 6-10% range");
s.addChart(pres.charts.BAR, [{ name: "Price / earnings", labels: ["Before savings", "With the target reached"], values: [m.deal.multipleBefore, m.deal.multipleAfter] }], {
  x: 0.6, y: 4.0, w: 7.6, h: 2.7, barDir: "bar", chartColors: [HEX.grey, HEX.add], ...chartText,
  showValue: true, dataLabelPosition: "outEnd", dataLabelFormatCode: '0.0"x"', valAxisHidden: true, showLegend: false,
  showTitle: true, title: "Price ÷ add-on EBITDA", titleFontFace: "+mn-lt", titleFontSize: 12, titleColor: HEX.slate,
  catAxisOrientation: "maxMin", valGridLine: { style: "none" },
});
box(s, "Without the savings, the fund pays about 80 times what the business earns. With them, about 13 times. Every scenario is tested against that target.",
  { x: 8.6, y: 4.3, w: 4.1, h: 2.0, fontSize: 15, color: CL.text2 });
s.addNotes("This is why the workforce question matters to the deal team. The add-on barely breaks even, so the multiple only becomes reasonable if the synergies land.");

// 4. What the deal buys -------------------------------------------------------------
pres.addSection({ title: "The options" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "The options" });
s.addText("No scenario touches the 187 roles the deal is buying", { placeholder: "title" });
const g = c.groups;
s.addChart(pres.charts.BAR, [
  { name: "Protected: what the deal buys", labels: g.map((x) => x.group), values: g.map((x) => (x.protected ? x.positions : 0)) },
  { name: "Work the platform already does", labels: g.map((x) => x.group), values: g.map((x) => (x.protected ? 0 : x.positions)) },
], { x: 0.6, y: 1.5, w: 7.8, h: 5.2, barDir: "bar", barGrouping: "stacked", chartColors: [HEX.add, HEX.grey], ...chartText,
  showValue: true, dataLabelPosition: "inEnd", dataLabelFormatCode: "#,##0;;;", dataLabelColor: "FFFFFF", catAxisOrientation: "maxMin",
  valAxisHidden: true, valGridLine: { style: "none" }, showLegend: true, legendPos: "b" });
box(s, [
  { text: "Protected", options: { bold: true, breakLine: true } },
  { text: "Hardware engineers, the factory, the supply chain, field service, and the developers who write the device code.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "In scope", options: { bold: true, breakLine: true } },
  { text: `${c.addonPositions - g[0].positions} roles in work the platform already does, plus the platform's ${m.layers.find((l) => l.layer === 3).positions} department leaders, most with only 3 direct reports.` },
], { x: 8.9, y: 1.7, w: 3.8, h: 4.5, fontSize: 15 });
s.addNotes("Starting from what the deal buys protects it by design. A cost case that starts with cut 10% everywhere cuts the engineers too.");

// 5. Three options ------------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "The options" });
s.addText("Three ways to integrate: only B lands near the target", { placeholder: "title" });
const lab = c.scenarios.map((x) => `${x.id}. ${x.name}`);
s.addChart(pres.charts.BAR, [
  { name: "Add-on: duplicate work", labels: lab, values: c.scenarios.map((x) => +(x.runRate - x.byLever["Platform layers"]).toFixed(2)) },
  { name: "Platform: narrow management layer", labels: lab, values: c.scenarios.map((x) => +x.byLever["Platform layers"].toFixed(2)) },
], { x: 0.6, y: 1.5, w: 8.2, h: 4.6, barDir: "bar", barGrouping: "stacked", chartColors: [HEX.add, HEX.plat], ...chartText,
  showValue: true, dataLabelPosition: "ctr", dataLabelFormatCode: '$0.0"M";;;', dataLabelColor: "FFFFFF", catAxisOrientation: "maxMin",
  valAxisLabelFormatCode: '$0"M"', valAxisMaxVal: 26, valAxisMinVal: 0, valAxisMajorUnit: 5, showLegend: true, legendPos: "b" });
const rows5 = c.scenarios.map((x) => [
  { text: x.id, options: { bold: true } }, { text: M(x.runRate) }, { text: P(x.pctTarget), options: { bold: x.id === "B" } }, { text: String(x.positionsRemoved) }]);
s.addTable([[{ text: "", options: { bold: true } }, { text: "Savings", options: { bold: true } }, { text: "Of target", options: { bold: true } }, { text: "Roles", options: { bold: true } }], ...rows5],
  { x: 9.2, y: 1.7, w: 3.5, colW: [0.5, 1.1, 1.0, 0.9], fontSize: 14, color: HEX.ink, border: { type: "solid", pt: 0.75, color: HEX.rule }, rowH: 0.45, fontFace: "Calibri" });
box(s, `Target: ${M(c.target)} a year. A falls far short; C overshoots by cutting sellers and the add-on's CEO.`, { x: 9.2, y: 4.0, w: 3.5, h: 1.6, fontSize: 14, color: CL.text2 });
s.addNotes("Each scenario is a setting on seven levers, and each setting removes a named list of roles, so every dollar traces back to a position. Visitors can change the levers themselves on the website.");

// 6. Why B ---------------------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "The options" });
s.addText("B pays back in under two years and keeps every engineer and seller", { placeholder: "title" });
const R = (label, f, bold) => [{ text: label, options: { color: HEX.slate } }, ...c.scenarios.map((x) => ({ text: f(x), options: { bold: bold && x.id === "B", fill: { color: x.id === "B" ? HEX.tint : "FFFFFF" } } }))];
const head = [{ text: "" }, ...c.scenarios.map((x) => ({ text: `${x.id}. ${x.name}`, options: { bold: true, fill: { color: x.id === "B" ? HEX.tint : "FFFFFF" } } }))];
s.addTable([head,
  R("Run-rate savings", (x) => `${M(x.runRate)} (${P(x.pctTarget)})`, true),
  R("Roles removed", (x) => `${x.positionsRemoved} (${P(x.addonShare)} of the add-on)`),
  R("Capability and sales roles removed", (x) => `${x.capabilityRemoved} capability, ${x.salesRemoved} sales`),
  R("One-time cost", (x) => M(x.oneTime)),
  R("Payback, with savings ramping up", (x) => `${x.payback.toFixed(1)} years`, true),
  R("Price ÷ (add-on EBITDA + savings)", (x) => `${x.multiple.toFixed(1)}x`),
  R("Department-leader spans", (x) => (x.deptLeaderSpan[0] === x.deptLeaderSpan[1] ? `${x.deptLeaderSpan[0]}` : `${x.deptLeaderSpan[0]}-${x.deptLeaderSpan[1]}`)),
], { x: 0.6, y: 1.5, w: 12.1, colW: [3.4, 2.9, 2.9, 2.9], fontSize: 14, color: HEX.ink, fontFace: "Calibri", rowH: 0.5,
  border: { type: "solid", pt: 0.75, color: HEX.rule }, valign: "middle" });
box(s, "One-time costs: severance (1-2 weeks per year of service), 3 months of benefits, retention awards (40% of base, WTW), and systems and advisors. B's total is 0.9x its annual savings, inside Deloitte's 0.5-1.5x range.",
  { x: 0.6, y: 5.85, w: 12.1, h: 0.8, fontSize: 13, color: CL.text2 });
s.addNotes("C looks better on paper, but it cuts four sellers the cross-sell plan depends on, removes the add-on's CEO, and takes out almost a quarter of the company. That is how synergies leak back out as attrition and lost revenue.");

// 7. The narrow layer ------------------------------------------------------------------
pres.addSection({ title: "The organization" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "The organization" });
s.addText("Nearly half of B comes from one layer, so test it before cutting it", { placeholder: "title" });
const sig = c.people.layerSignals;
stat(s, 0.6, 1.6, String(sig["Department leaders outside Sales"]), "department leaders outside Sales, every one with exactly 3 direct reports, all of them managers", CL.accent1, 3.7);
stat(s, 0.6, 3.5, M(B.byLever["Platform layers"]), `of B's ${M(B.runRate)} comes from merging them in pairs: each then runs 6-9 regional leaders`, CL.accent1, 3.7);
// before/after mini org chart
const node = (x, y, w, t, fill) => s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h: 0.42, rectRadius: 0.06, fill: { color: fill }, line: { color: fill }, objectName: t });
const lbl = (x, y, w, t, col = "FFFFFF") => box(s, t, { x, y, w, h: 0.42, fontSize: 12, color: col, align: "center", valign: "middle" });
[["Today", 4.9], ["Scenario B", 8.9]].forEach(([t, x0], k) => {
  box(s, t, { x: x0, y: 1.5, w: 3.6, h: 0.4, fontSize: 15, bold: true });
  node(x0 + 1.05, 2.05, 1.5, "head", HEX.ink); lbl(x0 + 1.05, 2.05, 1.5, "Function head");
  const dl = k === 0 ? 4 : 2;
  for (let i = 0; i < dl; i++) { const w = 3.4 / dl - 0.1; const x = x0 + i * (3.4 / dl); node(x, 2.85, w, "dl", HEX.plat); lbl(x, 2.85, w, k === 0 ? "Dept." : "Dept. leader"); }
  for (let i = 0; i < 12; i++) { const w = 3.4 / 12 - 0.04; node(x0 + i * (3.4 / 12), 3.65, w, "rl", HEX.mid); }
  box(s, k === 0 ? "4 department leaders x 3 regional leaders" : "2 department leaders x 6 regional leaders", { x: x0, y: 4.15, w: 3.6, h: 0.4, fontSize: 12, color: CL.text2 });
});
box(s, [
  { text: "The test (Jaques' levels of work)", options: { bold: true, breakLine: true } },
  { text: "A layer earns its place only if it does a distinct level of work. Ask: \"What is the longest piece of work you're accountable for?\" Same band as regional leaders: merge. Work two or more years out that no one below owns: keep the layer.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "The pilot", options: { bold: true, breakLine: true } },
  { text: "Finance first, 4 department leaders to 2, for one quarter. Tracked: decision speed, one-to-one time, an engagement pulse, regretted attrition." },
], { x: 4.9, y: 4.7, w: 7.8, h: 2.2, fontSize: 13 });
s.addNotes("The data shows a template-like layer, which points toward compression but doesn't prove it. Only interviews can measure the level of work, so the recommendation carries its own test and a pilot designed so it can fail.");

// 8. Change impact -------------------------------------------------------------------
pres.addSection({ title: "The people side" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "The people side" });
s.addText("The change lands on three groups, so the plan focuses there", { placeholder: "title" });
const LV = { L: ["Low", HEX.light, HEX.slate], M: ["Medium", HEX.mid, HEX.ink], H: ["High", HEX.dark, "FFFFFF"] };
const cell = (v) => ({ text: LV[v][0], options: { fill: { color: LV[v][1] }, color: LV[v][2], align: "center", bold: v === "H" } });
const strip = (g) => g.replace(/^(Add-on|Platform): /, "").replace(/^./, (ch) => ch.toUpperCase());
const imp = c.people.impact.filter((r) => !r.group.includes("everyone else") && !r.group.includes("protected capability"));
s.addTable([
  ["Group", "People", "Work", "Skills", "Manager", "Job security"].map((t) => ({ text: t, options: { bold: true } })),
  ...imp.map((r) => [{ text: `${r.company === "Platform" ? n.platform.split(" ")[0] + " " + n.platform.split(" ")[1] + " " + n.platform.split(" ")[2] : n.addon.split(" ").slice(0, 3).join(" ")}: ${strip(r.group)}`, options: { fontSize: 12 } },
    { text: String(r.positions), options: { align: "right" } }, cell(r.work), cell(r.skills), cell(r.manager), cell(r.jobSecurity)]),
], { x: 0.6, y: 1.45, w: 12.1, colW: [5.3, 1.0, 1.45, 1.45, 1.45, 1.45], fontSize: 12, color: HEX.ink, fontFace: "Calibri", rowH: 0.48,
  border: { type: "solid", pt: 1.5, color: "FFFFFF" }, valign: "middle" });
const prot = c.people.impact.find((r) => r.group.includes("protected capability"));
const rest = c.people.impact.find((r) => r.group.includes("everyone else"));
box(s, `Not shown: ${prot.positions} add-on people in protected roles and ${rest.positions} platform people, all rated low on every dimension. Ratings follow written rules in the model.`,
  { x: 0.6, y: 6.25, w: 12.1, h: 0.5, fontSize: 12, color: CL.text2 });
s.addNotes("The three groups to focus on: add-on people kept in consolidated areas get a new manager and lose colleagues; the merged department leaders double their teams; and 55 regional leaders get a new manager.");

// 9. Skills ----------------------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "The people side" });
s.addText("Skills: a knowledge handover in both directions, not a reskilling", { placeholder: "title" });
const kA = c.people.knowledge.addonAhead, kP = c.people.knowledge.platformAhead;
const kl = [...kA.map((k) => k.area), ...kP.map((k) => k.area)];
s.addChart(pres.charts.BAR, [
  { name: "Add-on jobs need more", labels: kl, values: [...kA.map((k) => k.gap), ...kP.map(() => 0)] },
  { name: "Platform jobs need more", labels: kl, values: [...kA.map(() => 0), ...kP.map((k) => k.gap)] },
], { x: 0.6, y: 1.45, w: 6.6, h: 5.2, barDir: "bar", barGrouping: "stacked", chartColors: [HEX.add, HEX.plat], ...chartText,
  showValue: true, dataLabelPosition: "inEnd", dataLabelFormatCode: "+0.0;-0.0;;", dataLabelColor: "FFFFFF", catAxisOrientation: "maxMin",
  valAxisLabelFormatCode: "+0.0;-0.0;0", showLegend: true, legendPos: "b", showTitle: true, title: "O*NET Knowledge level gap (0-7 scale), weighted by headcount",
  titleFontFace: "+mn-lt", titleFontSize: 11, titleColor: HEX.slate, catAxisLabelPos: "low" });
box(s, [
  { text: "Same occupations, different business", options: { bold: true, breakLine: true } },
  { text: "Most add-on roles in the consolidated areas, and most sellers, share an occupation with the platform. An accountant is an accountant. What differs is engineering knowledge on one side and commercial knowledge on the other.", options: { breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Three learning tracks", options: { bold: true, breakLine: true } },
  { text: "Sellers on both sides: sell the other company's product, through joint account calls.", options: { bullet: true, breakLine: true } },
  { text: "Platform teams: serve a hardware business, by shadowing the specialists B deliberately keeps.", options: { bullet: true, breakLine: true } },
  { text: "Merged department leaders: lead twice the team, through coaching one-to-ones.", options: { bullet: true, breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: "Each track includes a 5-minute daily drill, a pilot that could fail, and spaced recall, and is measured on Kirkpatrick's four levels.", options: { color: CL.text2 } },
], { x: 7.6, y: 1.5, w: 5.1, h: 5.3, fontSize: 13, paraSpaceAfter: 4 });
s.addNotes("The data turned the skills question around: it's not reskilling, it's a knowledge handover, and the teachers are the add-on specialists B keeps on purpose.");

// 10. Plan ------------------------------------------------------------------------------
pres.addSection({ title: "Next steps" });
s = pres.addSlide({ masterName: "Content", sectionTitle: "Next steps" });
s.addText("From model to Day 1: test, pilot, then roll out", { placeholder: "title" });
const phases = [
  ["Weeks 1-4", "Interviews", "30 conversations test five hypotheses, each with the answer that would disprove it."],
  ["Weeks 5-16", "Finance pilot", "One function merges 4 department leaders into 2. Four measures, fixed in advance."],
  ["Months 4-6", "Roll out", "The other functions follow if the pilot holds. The three learning tracks start."],
  ["Months 7-36", "Savings ramp", `40% of run rate in year 1, 80% in year 2, full ${M(B.runRate)} in year 3.`],
];
phases.forEach(([when, what, d], i) => {
  const x = 0.6 + i * 3.08;
  s.addShape(pres.shapes.CHEVRON, { x, y: 1.6, w: 2.95, h: 0.75, fill: { color: i === 0 ? HEX.ink : i === 3 ? HEX.add : HEX.dark }, line: { color: "FFFFFF" }, objectName: `phase${i}` });
  box(s, when, { x: x + 0.6, y: 1.6, w: 2.0, h: 0.75, fontSize: 14, bold: true, color: "FFFFFF", valign: "middle" });
  box(s, what, { x, y: 2.6, w: 2.85, h: 0.45, fontSize: 18, bold: true });
  box(s, d, { x, y: 3.1, w: 2.85, h: 1.4, fontSize: 13, color: CL.text2 });
});
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.6, y: 4.8, w: 12.1, h: 1.7, rectRadius: 0.08, fill: { color: HEX.paper }, line: { color: HEX.rule }, objectName: "checks" });
box(s, [
  { text: "Every go-live, checked the same way", options: { bold: true, breakLine: true } },
  { text: "Every person has exactly one manager in the new structure, the roster reconciles to payroll, and affected people hear before the general announcement.", options: { breakLine: true } },
  { text: "Decisions about individuals go through HR and legal, separately from the design work." },
], { x: 0.9, y: 5.0, w: 11.5, h: 1.4, fontSize: 14 });
s.addNotes("The order matters: nothing is cut until the interviews and the pilot have had a chance to prove the design wrong.");

// 11. Risks -----------------------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Next steps" });
s.addText("What would change the recommendation", { placeholder: "title" });
const itLight = c.levers.find((l) => l.lever === "IT infrastructure & support").options.find((o) => o.setting === "Light").runRate;
const risks = [
  ["Department leaders own multi-year work", "Interviews or the Finance pilot", `Keep the layer. B falls to ${M(B.runRate - B.byLever["Platform layers"])}, and the gap goes back to the levers.`],
  ["No one at the platform takes help-desk calls", "3 of 19 add-on IT roles have a platform match", `Keep the add-on help desk: B drops by ${M(itLight)}.`],
  ["Receiving teams already over capacity", "Backlogs and overtime in interviews", "Slow the back-office move, and phase it behind the pilot."],
  ["Kept specialists leave", "Retention take-up, exit interviews", `Retention awards for ${B.retentionRecipients} key people (${M(B.retention)}). Knowledge written down in the first 90 days.`],
];
s.addTable([["Risk", "How we'd see it", "What we'd do"].map((t) => ({ text: t, options: { bold: true } })), ...risks],
  { x: 0.6, y: 1.5, w: 12.1, colW: [3.9, 3.5, 4.7], fontSize: 14, color: HEX.ink, fontFace: "Calibri", rowH: 0.75, valign: "middle",
    border: { type: "solid", pt: 0.75, color: HEX.rule } });
s.addNotes("Every risk has a signal and a response decided in advance. That's the difference between a recommendation and a guess.");

// 12. Method & sources ------------------------------------------------------------------
s = pres.addSlide({ masterName: "Content", sectionTitle: "Next steps" });
s.addText("How it was built, and what to check", { placeholder: "title" });
box(s, [
  { text: "The method: five phases", options: { bold: true, breakLine: true } },
  ...["Baseline the organization: positions, job architecture, market pay", "Connect the workforce to the P&L: peers' 10-K filings, deal math",
    "Diagnose: duplication, spans and layers, skills and knowledge", "Design and size the options: levers, scenarios, a live modeler",
    "Plan the people side: interviews, change impact, learning, pilots"].map((t, i, arr) => ({ text: t, options: { bullet: { type: "number" }, breakLine: i < arr.length - 1 } })),
], { x: 0.6, y: 1.5, w: 6.0, h: 3.4, fontSize: 14, paraSpaceAfter: 6 });
box(s, [
  { text: "Sources", options: { bold: true, breakLine: true } },
  ...m.sources.map((x, i, arr) => ({ text: `${x.name}: ${x.license}`, options: { bullet: true, breakLine: i < arr.length - 1 } })),
], { x: 7.0, y: 1.5, w: 5.7, h: 2.6, fontSize: 13, paraSpaceAfter: 4 });
box(s, [
  { text: "Checks", options: { bold: true, breakLine: true } },
  { text: `${m.checks.passed} of ${m.checks.total} automated checks pass, and the website's modeler reproduces A, B and C exactly. The Excel model recomputes every scenario with live formulas.` },
], { x: 7.0, y: 3.4, w: 5.7, h: 1.5, fontSize: 13 });
box(s, "This site includes information from the O*NET 31.0 Database by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA), used under the CC BY 4.0 license. O*NET® is a trademark of USDOL/ETA. Some information was modified; USDOL/ETA has not approved, endorsed, or tested these modifications.",
  { x: 0.6, y: 5.9, w: 12.1, h: 0.8, fontSize: 10, color: CL.text2 });
s.addNotes("Everything is on GitHub: the code, the data, the checks and the AI-use log.");

(async () => {
  const out = path.join(__dirname, "Where_the_13.6M_comes_from.pptx");
  await pres.writeFile({ fileName: out });
  await applyTheme(out, THEME);
  console.log("wrote", out);
})();
