"""
Step 05: Attach O*NET 31.0 skill requirements to every occupation in both companies.

O*NET (U.S. Department of Labor, CC BY 4.0) rates 35 skills for each occupation:
  10 Essential Skills (e.g. Critical Thinking, Active Listening)
  25 Transferable Skills (e.g. Negotiation, Programming, Quality Control Analysis)
on two scales: Importance (IM, 1-5) and Level (LV, 0-7).

Coverage rule: O*NET rates detailed codes such as 11-9199.02, and some
"All Other" SOC codes (e.g. 11-9199.00) have no ratings of their own. When the
.00 code is unrated, the average of its rated child codes is used and the row is
flagged (onet_source = "average of child codes").

Proxy rule: a few BLS codes have no O*NET ratings at all (BLS combined codes,
codes merged in SOC 2018, or unrated "All Other" codes). They use the nearest
rated O*NET occupation(s) in PROXY, with a confidence rating.

Outputs
  data/clean/onet_skill_requirements.csv  one row per SOC x skill
  data/clean/skill_demand_by_company.csv  headcount-weighted importance per skill,
      platform vs add-on vs combined (where the combined org's skill needs sit)
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ROOT / "data" / "clean"
RAW = ROOT / "data" / "raw" / "onet"

PROXY = {  # BLS SOC -> (O*NET codes to average, confidence, reason)
    "13-1020": (["13-1023.00"], "high", "BLS combined code Buyers and Purchasing Agents; non-retail purchasing agents are the relevant part"),
    "51-2028": (["51-2022.00", "51-2023.00"], "high", "SOC 2018 merged Electrical/Electronic and Electromechanical Equipment Assemblers; O*NET still rates both"),
    "53-1047": (["53-1042.00", "53-1043.00"], "high", "SOC 2018 merged these two transport and material-moving supervisor codes"),
    "51-2090": (["51-2092.00"], "medium", "Miscellaneous Assemblers and Fabricators; Team Assemblers is the largest rated member"),
    "13-2051": (["13-2031.00"], "medium", "Financial and Investment Analysts unrated in O*NET 31.0; Budget Analysts is the closest corporate-finance role"),
    "41-9099": (["41-4011.00"], "low", "Sales and Related Workers, All Other (unrated); technical-products sales reps used for a hardware maker"),
    "51-9199": (["51-9198.00"], "low", "Production Workers, All Other (unrated); Helpers--Production Workers used"),
}

frames = []
for f, group in [("Essential_Skills", "Essential"), ("Transferable_Skills", "Transferable")]:
    d = pd.read_excel(RAW / f"{f}.xlsx")
    d["skill_group"] = group
    frames.append(d)
sk = pd.concat(frames)
sk = sk[sk["Recommend Suppress"] != "Y"]
sk["soc_code"] = sk["O*NET-SOC Code"].str[:7]
wide = sk.pivot_table(index=["O*NET-SOC Code", "soc_code", "Element Name", "skill_group"],
                      columns="Scale ID", values="Data Value").reset_index()

plat = pd.read_csv(CLEAN / "platform_positions_priced.csv")
addon = pd.read_csv(CLEAN / "addon_positions.csv")
needed = sorted(set(plat.soc_code) | set(addon.soc_code))

rows = []
for soc in needed:
    exact = wide[wide["O*NET-SOC Code"] == soc + ".00"]
    if soc in PROXY:
        codes, conf, why = PROXY[soc]
        src = f"proxy ({conf}): " + ", ".join(codes) + " - " + why
        use = wide[wide["O*NET-SOC Code"].isin(codes)].groupby(["Element Name", "skill_group"])[["IM", "LV"]].mean().reset_index()
    elif len(exact):
        src = "O*NET " + soc + ".00"
        use = exact
    else:
        kids = wide[wide.soc_code == soc]
        if kids.empty:
            continue
        src = "average of child codes: " + ", ".join(sorted(kids["O*NET-SOC Code"].unique()))
        use = kids.groupby(["Element Name", "skill_group"])[["IM", "LV"]].mean().reset_index()
    for _, r in use.iterrows():
        rows.append({"soc_code": soc, "skill": r["Element Name"], "skill_group": r["skill_group"],
                     "importance": round(r["IM"], 2), "level": round(r["LV"], 2), "onet_source": src})
req = pd.DataFrame(rows)
req.to_csv(CLEAN / "onet_skill_requirements.csv", index=False)

missing = [s for s in needed if s not in set(req.soc_code)]
flagged = req[req.onet_source.str.startswith("average")].soc_code.unique().tolist()
proxied = req[req.onet_source.str.startswith("proxy")].soc_code.unique().tolist()

# ---- Headcount-weighted skill demand ----------------------------------------
def demand(df, label):
    hc = df.groupby("soc_code").size().rename("headcount").reset_index()
    m = req.merge(hc, on="soc_code")
    g = m.groupby(["skill", "skill_group"]).apply(
        lambda x: pd.Series({"weighted_importance": (x.importance * x.headcount).sum() / x.headcount.sum(),
                             "weighted_level": (x.level * x.headcount).sum() / x.headcount.sum()}),
        include_groups=False).reset_index()
    g["company"] = label
    return g

combined = pd.concat([plat[["soc_code"]], addon[["soc_code"]]])
dem = pd.concat([demand(plat, "Platform"), demand(addon, "Add-on"), demand(combined, "Combined")])
dem = dem.round(2).pivot_table(index=["skill", "skill_group"], columns="company",
                               values=["weighted_importance", "weighted_level"])
dem.columns = [f"{a}_{b}".replace("weighted_", "") for a, b in dem.columns]
dem = dem.reset_index()
dem["importance_gap_addon_minus_platform"] = (dem["importance_Add-on"] - dem["importance_Platform"]).round(2)
dem = dem.sort_values("importance_gap_addon_minus_platform", ascending=False)
dem.to_csv(CLEAN / "skill_demand_by_company.csv", index=False)

print(f"SOC codes needed: {len(needed)} | with O*NET ratings: {req.soc_code.nunique()} | missing: {missing}")
print("Rated via child-code average:", flagged)
print("Rated via documented proxy:", proxied)
print(dem[["skill", "importance_Platform", "importance_Add-on", "importance_Combined",
           "importance_gap_addon_minus_platform"]].to_string(index=False))
