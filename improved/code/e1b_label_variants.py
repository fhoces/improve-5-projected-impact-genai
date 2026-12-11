"""Block E, diagnostic: further attempts to reproduce the authors' occupation file from the public task labels.
(1) O*NET task lists of releases 24.3 and 26.3: tasks without a label dropped, or counted at zero exposure;
(2) task weights from O*NET 24.3 task ratings, importance (IM) or relevance (RT).
Output out/exposure_rebuild_check.txt (with the variants of e1_exposure.py)."""
import pathlib
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent
VAL = {"T0": 0, "T1": 0, "T2": 70, "T3": 95, "T4": 100}


def score(s, pw):
    d = (s.reindex(pw.index) - pw).abs()
    return int(s.reindex(pw.index).notna().sum()), int((d <= 0.0051).sum()), int((d <= 0.5).sum()), float(d.median())


def main():
    lab = pd.read_csv(W / "inputs/automation_gpt4_human_labels.tsv", sep="\t", dtype=str)
    lab["v"] = lab.gpt4_automation.map(VAL); lab["Task ID"] = lab["Task ID"].astype(int)
    pw = pd.read_csv(W / "inputs/supp_exposure_by_occupation.csv", dtype=str)
    pw = pw.set_index("Occupation Code")["Exposure to AI Automation (% of tasks)"].astype(float)
    L = []
    ex = pd.read_csv(W / "out/exposure_rebuilt.csv", dtype={"soc": str}).set_index("soc")
    for c in ["all_pool", "all_onet", "typed_pool", "typed_onet"]:
        L.append("variant %-34s codes %3d  equal to 0.01: %3d  within 0.5: %3d  median abs gap %.2f" % ((c,) + score(ex[c], pw)))
    lv = lab.drop_duplicates("Task ID").set_index("Task ID").v
    for rel in ["24_3", "26_3"]:
        t = pd.read_csv(W / f"inputs/onet/db_{rel}_Task_Statements.txt", sep="\t")
        t["v"] = t["Task ID"].map(lv); t["soc"] = t["O*NET-SOC Code"].str[:7]
        for mode in ["drop", "zero"]:
            tt = t.assign(v=t.v.fillna(0)) if mode == "zero" else t.dropna(subset=["v"])
            L.append("variant %-34s codes %3d  equal to 0.01: %3d  within 0.5: %3d  median abs gap %.2f" % ((f"O*NET {rel} tasks, unlabelled {mode}",) + score(tt.groupby("soc").v.mean(), pw)))
    r = pd.read_csv(W / "inputs/onet/db_24_3_Task_Ratings.txt", sep="\t")
    for sc in ["IM", "RT"]:
        w = r[r["Scale ID"] == sc].groupby(["O*NET-SOC Code", "Task ID"])["Data Value"].mean().rename("w").reset_index()
        m = lab.merge(w, on=["O*NET-SOC Code", "Task ID"], how="inner")
        m["soc"] = m["O*NET-SOC Code"].str[:7]; m["wv"] = m.w * m.v
        s = m.groupby("soc").wv.sum() / m.groupby("soc").w.sum()
        L.append("variant %-34s codes %3d  equal to 0.01: %3d  within 0.5: %3d  median abs gap %.2f" % ((f"O*NET 24.3 {sc} weights",) + score(s, pw)))
    best = max(int(l.split("equal to 0.01:")[1].split()[0]) for l in L)
    L.append(f"best variant: {best} of {len(pw)} values equal to 0.01; the public labels do not reproduce the authors' file (rebuild kept as a diagnostic)")
    (W / "out/exposure_rebuild_check.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
