"""Block E, step 1: rebuild the authors' occupation exposure file from the task-level labels.

Rule printed on the page (TXT lines 372 to 379): T0 and T1 = 0, T2 = 70, T3 = 95, T4 = 100;
occupation exposure = mean of the task values. Variants tried (the page does not say): which tasks enter (all, or only
those with a task type, Core or Supplemental) and how O*NET 8-digit codes fold into SOC 6-digit codes (pool all
tasks, or mean of the O*NET-code means). The label column is GPT-4: the human column rates only 100 of the
19,264 tasks. The variant kept is the one that reproduces the authors' CSV best.
Output: out/exposure_rebuilt.csv (one row per SOC code: the variants and the authors' value).
"""
import sys, pathlib
import pandas as pd, numpy as np

W = pathlib.Path(__file__).resolve().parent.parent
LAB = W / "inputs/automation_gpt4_human_labels.tsv"
CSV = W / "inputs/supp_exposure_by_occupation.csv"

BASE = {"T0": 0, "T1": 0, "T2": 70, "T3": 95, "T4": 100}       # PWBM baseline (Table A1)
ELOU = {"T0": 0, "T1": 25, "T2": 50, "T3": 75, "T4": 100}      # Eloundou et al. scores (Table A1)
EXPD = {"T0": 0, "T1": 25, "T2": 70, "T3": 95, "T4": 100}      # PWBM expanded (Table A1)
SCHEMES = {"base": BASE, "elou": ELOU, "expd": EXPD}


def load_labels():
    lab = pd.read_csv(LAB, sep="\t", dtype=str)
    lab["soc"] = lab["O*NET-SOC Code"].str[:7]
    return lab


def occupation_exposure(lab, scheme, fold, tasks="all", column="gpt4_automation"):
    if tasks == "typed":
        lab = lab[lab["Task Type"].notna()]
    v = lab[column].map(SCHEMES[scheme])
    if v.isna().any():
        bad = lab.loc[v.isna(), column].unique()
        raise SystemExit(f"unknown labels in {column}: {bad}")
    d = lab.assign(v=v)
    if fold == "pool":
        return d.groupby("soc")["v"].mean()
    m = d.groupby(["soc", "O*NET-SOC Code"])["v"].mean()
    return m.groupby(level="soc").mean()


def main():
    lab = load_labels()
    pw = pd.read_csv(CSV, dtype={"Occupation Code": str})
    pw = pw.rename(columns={"Occupation Code": "soc", "Exposure to AI Automation (% of tasks)": "pwbm"})
    out = pw[["soc", "Occupation Group Code", "Occupation Title", "pwbm"]].set_index("soc")
    report = []
    for tasks in ["all", "typed"]:
        for fold in ["pool", "onet"]:
            s = occupation_exposure(lab, "base", fold, tasks)
            name = f"{tasks}_{fold}"
            out[name] = s.reindex(out.index)
            diff = (out[name] - out["pwbm"]).abs()
            n_in = out[name].notna().sum()
            report.append((name, n_in, int((diff <= 0.0051).sum()), int((diff <= 0.5).sum()), float(diff.max())))
    for r in report:
        print("variant %-11s matched codes %3d  equal to 0.01: %3d  within 0.5: %3d  max abs diff %.3f" % r)
    best = max(report, key=lambda r: (r[2], r[3]))[0]
    print("kept:", best)
    tasks, fold = best.split("_")
    for sch in ["base", "elou", "expd"]:
        out[f"kept_{sch}"] = occupation_exposure(lab, sch, fold, tasks).reindex(out.index)
    # SOC codes in the labels that the authors' file does not have (reported only)
    extra = sorted(set(lab["soc"]) - set(out.index))
    print("SOC codes in labels not in the authors' file:", len(extra))
    out.attrs["kept"] = best
    (W / "out").mkdir(exist_ok=True)
    out.reset_index().to_csv(W / "out/exposure_rebuilt.csv", index=False)
    (W / "out/exposure_variant.txt").write_text(best + "\n")


if __name__ == "__main__":
    main()
