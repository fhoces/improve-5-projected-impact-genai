"""Block T, step 2: the TFP path and the main output (choices T5 to T14 in out/choices.tsv).

Long-run change in TFP = GDP share of tasks impacted x cost savings (TXT lines 362 to 366), times the adoption
rate (line 369):
    L(t) = I(t) x c(t) x s x A(t)                                   (percent of TFP)
    I(t): impacted share, 0.23 x E in 2025 to 15 x E/40 in 2045, linear, flat after (E from block E)
    c(t): labor cost savings, 0.25 in 2025 to 0.40 in 2045, linear, flat after
    s: labor's share of income from exposed tasks, 0.535 (Acemoglu 2024)
    g(t) = L(t) - L(t-1) + 0.04 x A(t)   for t = 2025 ... 2075  (percentage points)
    level(T) = 100 x (product over 2025..T of (1 + g/100) - 1)
No value of Figure 5 is an input. The frozen run (no switches) is the verdict; every switch is a diagnostic.
Writes out/tfp_path.csv and out/main_output.json for the frozen run; prints the three horizons.
"""
import argparse, json, pathlib, sys
import numpy as np, pandas as pd

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1_adoption as t1

W = pathlib.Path(__file__).resolve().parent.parent
FROZEN = dict(E=None, w0=0.23, I_end_at40=15.0, ramp_start=2025, I_end_year=2045, c0=0.25, c1=0.40, c_end_year=2045,
              s=0.535, boost=0.04, year0=2022, first=2025, last=2075, form="logit", anchor="mean", compound=True,
              count_from_first=True)


def ramp(t, y0, y1, v0, v1):
    t = np.asarray(t, float)
    return np.where(t <= y0, v0, np.where(t >= y1, v1, v0 + (v1 - v0) * (t - y0) / (y1 - y0)))


def run(p):
    f = t1.fit(p["form"])
    A, _, _ = t1.curve(f, p["anchor"])
    years = np.arange(p["first"] - 1, p["last"] + 1)
    E = p["E"]
    I = ramp(years, p["ramp_start"], p["I_end_year"], p["w0"] * E, p["I_end_at40"] * E / 40.0)
    c = ramp(years, p["ramp_start"], p["c_end_year"], p["c0"], p["c1"])
    a = A(years - p["year0"])
    L = I * c * p["s"] * a
    if not p["count_from_first"]:
        L = L.copy()
        L[0] = 0.0  # count every gain of adoption since 2022 as if it came in the first projected year
    g = np.diff(L) + p["boost"] * a[1:]
    yrs = years[1:]
    lvl = 100 * (np.cumprod(1 + g / 100) - 1) if p["compound"] else np.cumsum(g)
    return pd.DataFrame({"year": yrs, "impacted_share_pct": I[1:], "cost_savings": c[1:], "adoption": a[1:],
                         "L_pct": L[1:], "growth_contribution_pp": g, "level_pct": lvl})


def horizons(df):
    return {y: float(df.loc[df.year == y, "level_pct"].iloc[0]) for y in (2035, 2055, 2075)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", nargs="*", default=[], help="diagnostic overrides, key=value")
    a = ap.parse_args()
    p = dict(FROZEN)
    p["E"] = json.load(open(W / "out/exposure_share.json"))["exposed_share_pct"]
    for kv in a.set:
        k, v = kv.split("=")
        p[k] = type(FROZEN[k])(v) if FROZEN[k] is not None and not isinstance(FROZEN[k], bool) else (v == "True" if isinstance(FROZEN[k], bool) else float(v))
    df = run(p)
    h = horizons(df)
    pk = df.loc[df.growth_contribution_pp.idxmax()]
    print(f"levels: 2035 {h[2035]:.3f}  2055 {h[2055]:.3f}  2075 {h[2075]:.3f}  | peak contribution {pk.growth_contribution_pp:.3f} pp in {int(pk.year)}")
    if not a.set:
        df.to_csv(W / "out/tfp_path.csv", index=False)
        json.dump({"params": p, "levels": h, "peak_pp": float(pk.growth_contribution_pp), "peak_year": int(pk.year)},
                  open(W / "out/main_output.json", "w"), indent=1)


if __name__ == "__main__":
    main()
