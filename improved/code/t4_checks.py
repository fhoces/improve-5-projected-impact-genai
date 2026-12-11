"""Writes out/checks.txt: block E checks (from out/checks_E.txt), the main output against the page under the match
rule, the Figure 5 path as a diagnostic, and the arithmetic sanity line on the printed Figure 5 series."""
import json, pathlib
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent
FIG5 = [0.010802786, 0.047540123, 0.090757899, 0.118744222, 0.15371562, 0.179360364, 0.193256977, 0.196060982,
        0.192257829, 0.184990589, 0.174517689, 0.161059678, 0.144697917, 0.128171601, 0.110082595, 0.091724666,
        0.075640517, 0.062992858, 0.054890094, 0.050377588, 0.048035456, 0.046539723, 0.045455927, 0.045260591,
        0.04512266, 0.044412418, 0.043268051, 0.042093501, 0.041928716, 0.041810551, 0.040957377, 0.039671456,
        0.038339403, 0.038149917, 0.038347493, 0.038526317]  # TXT lines 313 to 349, years 2025 to 2060; comparison only
PRINTED = {2035: (1.5, 1), 2055: (3.0, None), 2075: (3.7, 1)}  # value, printed decimals (TXT lines 61, 65, 351)
# 2055 is printed as "nearly 3" and "3": rounding at zero decimals would accept 2.5 to 3.5, so 2055 is held to
# 4 percent of 3 or of 2.947 (Figure 5 compounded) only.


def verdict(ours, target, dec, alt=None):
    within = abs(ours / target - 1) <= 0.04
    rounds = dec is not None and round(ours, dec) == target
    w_alt = alt is not None and abs(ours / alt - 1) <= 0.04
    return within or rounds or w_alt, within, rounds, w_alt


def main():
    L = ["BLOCK E (exposure)"] + (W / "out/checks_E.txt").read_text().strip().split("\n")
    L += ["", "BLOCK E, rebuild of the authors' file from the public task labels (diagnostic; 784 values in the authors' file)"]
    L += (W / "out/exposure_rebuild_check.txt").read_text().strip().split("\n")
    L += ["", "BLOCK E, OEWS state sums against national files (the cost of using the state sum for 2023)"]
    L += (W / "out/oews_state_vs_national.txt").read_text().strip().split("\n")
    m = json.load(open(W / "out/main_output.json"))
    h = {int(k): v for k, v in m["levels"].items()}
    fig5 = pd.Series(FIG5, index=range(2025, 2061))
    cum = 100 * (np.cumprod(1 + fig5 / 100) - 1)
    L += ["", "SANITY (arithmetic on printed values only, not the chain): compounding the printed Figure 5 series gives "
          f"{cum[2035]:.3f} by 2035, {cum[2055]:.3f} by 2055, {cum[2060]:.3f} by 2060 (the series ends in 2060)"]
    L += ["", "MAIN OUTPUT, frozen run (choices.tsv hash at freeze deaff224...), match rule: 2035 and 2075 within 4 percent of the printed value in levels or rounding to the printed digits; 2055 within 4 percent of 3 or of 2.947"]
    hits = []
    for y, (t, dec) in PRINTED.items():
        alt = float(cum[2055]) if y == 2055 else None
        ok, within, rounds, w_alt = verdict(h[y], t, dec, alt)
        hits.append(ok)
        extra = f"; against 2.947 from Figure 5: {100*(h[y]/alt-1):+.1f} percent" if alt else ""
        L.append(f"level effect by {y}: ours {h[y]:.3f} | printed {t} | {100*(h[y]/t-1):+.1f} percent{extra} | {'MATCH' if ok else 'MISS'}")
    L.append(f"verdict: {'MATCH on all three horizons' if all(hits) else 'MISS (' + str(sum(hits)) + ' of 3 horizons within the rule)'}")
    path = pd.read_csv(W / "out/tfp_path.csv").set_index("year")
    L += ["", "DIAGNOSTIC, the yearly path against Figure 5 (not the verdict)",
          f"peak contribution: ours {m['peak_pp']:.3f} pp in {m['peak_year']} | printed 0.2 pp in 2032 (TXT line 64), Figure 5 maximum {fig5.max():.3f} in {fig5.idxmax()}"]
    for y in (2025, 2027, 2030, 2032, 2035, 2040, 2045, 2050, 2055, 2060):
        L.append(f"contribution {y}: ours {path.loc[y,'growth_contribution_pp']:.4f} | Figure 5 {fig5[y]:.4f}")
    d = pd.read_csv(W / "out/diagnostics.csv")
    L += ["", "DIAGNOSTIC, one choice changed at a time (out/diagnostics.csv): levels by 2035, 2055, 2075"]
    for _, r in d.iterrows():
        L.append(f"{r.variant}: {r.level_2035:.3f}, {r.level_2055:.3f}, {r.level_2075:.3f}")
    ex = d[d.variant.str.startswith("expanded")].iloc[0]
    L.append(f"expanded against baseline by 2075: ours {ex.level_2075:.3f} / {h[2075]:.3f} = {ex.level_2075/h[2075]:.3f} | printed 4.4 / 3.7 = {4.4/3.7:.3f}")
    txt = "\n".join(L) + "\n"
    assert chr(0x2014) not in txt
    (W / "out/checks.txt").write_text(txt)
    print(txt)


if __name__ == "__main__":
    main()
