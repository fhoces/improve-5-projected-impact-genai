"""Block T, step 3: diagnostics. What each unstated choice does to the three horizons. Never the verdict.
Writes out/diagnostics.csv. The frozen run is the first line."""
import json, pathlib, sys
import pandas as pd
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t2_tfp as t2

W = pathlib.Path(__file__).resolve().parent.parent
E = json.load(open(W / "out/exposure_share.json"))["exposed_share_pct"]
VARIANTS = [
    ("frozen run (the verdict)", {}),
    ("no lasting boost (T11)", {"boost": 0.0}),
    ("cost savings reach 40 percent in 2055 (T8)", {"c_end_year": 2055}),
    ("cost savings reach 40 percent in 2035 (T8)", {"c_end_year": 2035}),
    ("impacted share reaches 15 percent in 2035 (T7)", {"I_end_year": 2035}),
    ("labor share 0.576, unadjusted (T9)", {"s": 0.576}),
    ("exposed share 40 as printed (T5)", {"E": 40.0}),
    ("adoption fitted in levels, not logit (T1)", {"form": "level"}),
    ("adoption curve through the generative AI 2024 point (T2)", {"anchor": "ai"}),
    ("adoption gains since 2022 counted from 2025 (T12)", {"count_from_first": False}),
    ("levels summed, not compounded (T13)", {"compound": False}),
    ("expanded exposure, 48 as printed (Table A1; printed 4.4 by 2075)", {"E": 48.0}),
]
rows = []
for name, over in VARIANTS:
    p = dict(t2.FROZEN); p["E"] = E; p.update(over)
    df = t2.run(p); h = t2.horizons(df)
    pk = df.loc[df.growth_contribution_pp.idxmax()]
    rows.append({"variant": name, "level_2035": round(h[2035], 3), "level_2055": round(h[2055], 3), "level_2075": round(h[2075], 3),
                 "peak_pp": round(float(pk.growth_contribution_pp), 3), "peak_year": int(pk.year),
                 "contribution_2025_pp": round(float(df.growth_contribution_pp.iloc[0]), 4)})
out = pd.DataFrame(rows)
out.to_csv(W / "out/diagnostics.csv", index=False)
print(out.to_string(index=False))
