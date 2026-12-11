"""Block E, step 3: exposure shares from the authors' occupation file and OEWS, against the printed numbers.

Weights: wage income (TOT_EMP x A_MEAN) summed over May 2021 to May 2024 (TXT line 381). Years: national files
for 2021, 2022 and 2024, the state sum for 2023 (switch --years all_state uses the state sum for every year).
Occupations: the 784 codes of the authors' file; the 47 OEWS residual codes ("all other") are not in it and are
left out (switch --residuals zero counts them with zero exposure).
Writes out/checks_E.txt and out/exposure_share.json (the share used by block T).
"""
import argparse, json, pathlib
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent

# printed values, TXT = database/text/5/1.txt of the census project
FIG1 = {"0%": 29.35434322, "0-50%": 28.60504372, "50-90%": 15.44754568, "90-99%": 25.48053792, "100%": 1.112529457}
FIG4 = {"0%": 9.898975767, "0-50%": 11.53608508, "50-90%": 11.88876313, "90-99%": 6.532440466, "100%": -0.734282219}
TABLE1 = {"Office and Administrative Support Occupations": 75.5, "Business and Financial Operations Occupations": 68.4,
          "Computer and Mathematical Occupations": 62.6, "Sales and Related Occupations": 60.1,
          "Management Occupations": 49.9, "Legal Occupations": 47.5,
          "Arts, Design, Entertainment, Sports, and Media Occupations": 45.8,
          "Architecture and Engineering Occupations": 40.7, "Life, Physical, and Social Science Occupations": 31.0,
          "Educational Instruction and Library Occupations": 29.5, "Community and Social Service Occupations": 27.5,
          "Healthcare Practitioners and Technical Occupations": 23.1, "Protective Service Occupations": 20.7,
          "Transportation and Material Moving Occupations": 20.0, "Food Preparation and Serving Related Occupations": 18.1,
          "Personal Care and Service Occupations": 17.5, "Healthcare Support Occupations": 15.5,
          "Production Occupations": 14.4, "Installation, Maintenance, and Repair Occupations": 13.1,
          "Farming, Fishing, and Forestry Occupations": 9.7, "Construction and Extraction Occupations": 8.9,
          "Building and Grounds Cleaning and Maintenance Occupations": 2.6}


def load(years_mode):
    o = pd.read_csv(W / "out/oews_occ_year.csv", dtype={"soc": str})
    if years_mode == "mixed":
        keep = ((o.source == "national") & o.year.isin([2021, 2022, 2024])) | ((o.source == "state_sum") & (o.year == 2023))
    else:
        keep = o.source == "state_sum"
    return o[keep]


def share(o, ex, col, residuals):
    m = o.merge(ex[["soc", col]], on="soc", how="left")
    if residuals == "zero":
        m[col] = m[col].fillna(0)
    m = m.dropna(subset=[col, "wage_income"])
    return float((m.wage_income * m[col]).sum() / m.wage_income.sum())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", default="mixed", choices=["mixed", "all_state"])
    ap.add_argument("--residuals", default="drop", choices=["drop", "zero"])
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    ex = pd.read_csv(W / "out/exposure_rebuilt.csv", dtype={"soc": str})
    o = load(a.years)
    L = []
    s_pw = share(o, ex, "pwbm", a.residuals)
    L.append(f"exposed share of labor income, authors' file, wage income 2021-2024 ({a.years}, residuals {a.residuals}): ours {s_pw:.2f} | printed 40 (TXT line 242) | {'rounds to 40' if round(s_pw) == 40 else 'does not round to 40'}")
    s_b, s_e, s_x = (share(o, ex, c, a.residuals) for c in ("kept_base", "kept_elou", "kept_expd"))
    L.append(f"diagnostic, rebuilt from public labels: baseline {s_b:.2f} (printed 40), Eloundou scores {s_e:.2f} (printed 38, TXT line 419), expanded {s_x:.2f} (printed 48)")
    L.append(f"diagnostic, ratios to the baseline: Eloundou {s_e/s_b:.3f} (printed 38/40 = 0.950), expanded {s_x/s_b:.3f} (printed 48/40 = 1.200)")
    # Figure 1, the 42 percent and Figure 4 bin TASKS, not occupations: no occupation of the authors' file is at
    # exactly 100, while Figure 1 has a 100% bin, and its three exposed bins add to 42. Employment of an occupation
    # is spread equally over its tasks by T category. The authors' task labels are not published: the public
    # labels (diagnostic; they do not reproduce the authors' file, see e1) give the shares below.
    e = pd.read_csv(W / "out/oews_occ_year.csv", dtype={"soc": str})
    n24 = e[(e.year == 2024) & (e.source == "national")].merge(ex[["soc", "pwbm"]], on="soc")
    n21 = e[(e.year == 2021) & (e.source == "national")].merge(ex[["soc", "pwbm"]], on="soc")
    implied = 0.70 * FIG1["50-90%"] + 0.95 * FIG1["90-99%"] + 1.00 * FIG1["100%"]
    ew = np.average(n24.pwbm, weights=n24.emp)
    L.append(f"consistency, employment-weighted mean of the authors' file, 2024: ours {ew:.2f} | implied by Figure 1 shares x (70, 95, 100): {implied:.2f}")
    lab = pd.read_csv(W / "inputs/automation_gpt4_human_labels.tsv", sep="\t", dtype=str)
    lab["soc"] = lab["O*NET-SOC Code"].str[:7]
    tshare = pd.crosstab(lab.soc, lab.gpt4_automation, normalize="index")
    names = {"T0": "0%", "T1": "0-50%", "T2": "50-90%", "T3": "90-99%", "T4": "100%"}
    def fig(frame):
        m = frame.merge(tshare, left_on="soc", right_index=True)
        return {names[t]: float((m.emp * m[t]).sum()) for t in names}
    a24, a21 = fig(n24), fig(n21)
    tot = sum(a24.values())
    for k, v in FIG1.items():
        L.append(f"Figure 1 diagnostic (public labels), share of 2024 employment, {k}: ours {100*a24[k]/tot:.2f} | printed {v:.2f}")
    L.append(f"share of jobs exposed (T2 to T4) diagnostic (public labels): ours {100*(a24['50-90%']+a24['90-99%']+a24['100%'])/tot:.2f} | printed around 42 (TXT line 76; Figure 1 bins add to {FIG1['50-90%']+FIG1['90-99%']+FIG1['100%']:.2f})")
    for k, v in FIG4.items():
        L.append(f"Figure 4 diagnostic (public labels), employment change 2021 to 2024, {k}: ours {100*(a24[k]/a21[k]-1):.2f} | printed {v:.2f}")
    # Table 1 under three weightings (diagnostic: the page does not say which)
    oo = o.merge(ex[["soc", "pwbm", "Occupation Group Code"]], on="soc").dropna(subset=["wage_income"])
    grp = pd.read_csv(W / "inputs/supp_exposure_by_occupation.csv", dtype=str)[["Occupation Group Code", "Occupation Group Title"]].drop_duplicates()
    titles = dict(zip(grp.iloc[:, 0], grp.iloc[:, 1]))
    res = {}
    for wname, wcol, frame in [("wage income 2021-24", "wage_income", oo), ("employment 2024", "emp", n24.assign(**{"Occupation Group Code": n24.soc.str[:2] + "-0000"})),
                               ("unweighted", None, ex)]:
        if wcol is None:
            g = frame.groupby("Occupation Group Code").pwbm.mean()
        else:
            g = frame.groupby("Occupation Group Code").apply(lambda d: np.average(d.pwbm, weights=d[wcol]), include_groups=False)
        diffs = [abs(g[c] - TABLE1[titles[c]]) for c in g.index]
        res[wname] = (sum(d <= 0.05 for d in diffs), max(diffs))
        L.append(f"Table 1 diagnostic, weights {wname}: groups equal to one decimal {res[wname][0]} of 22, largest gap {res[wname][1]:.2f}")
    txt = "\n".join(L)
    if not a.quiet:
        print(txt)
    if a.years == "mixed" and a.residuals == "drop":
        (W / "out/checks_E.txt").write_text(txt + "\n")
        json.dump({"exposed_share_pct": s_pw, "expanded_ratio_rebuilt": s_x / s_b}, open(W / "out/exposure_share.json", "w"), indent=1)


if __name__ == "__main__":
    main()
