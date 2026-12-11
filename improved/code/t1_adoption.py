"""Block T, step 1: the adoption curve of generative AI at work (choices T1 to T4 in out/choices.tsv).

The page: "we combine the adoption curves for the other four technologies, extract a common time component,
and extrapolate the curve out to 35 years from mass-market introduction" (TXT line 433). Data: the at-work panel
of Figure 3 (inputs/figure3_adoption.tsv). Fit, closed-form OLS (no optimizer, no randomness):
    logit(share/100) = a_tech + b * log(1 + years since introduction)
Common curve P(s) at the mean of the four intercepts (or, switch, through the generative AI 2024 point);
A(s) = P(s) / P(35), and A = 1 from year 35 on. Switch --form level fits the share itself instead of its logit.
"""
import pathlib
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent
HORIZON = 35


def load():
    d = pd.read_csv(W / "inputs/figure3_adoption.tsv", sep="\t", comment="#")
    d = d[d.panel == "at work"]
    d["tech"] = d.label.str.split(" (", regex=False).str[0]
    return d


def fit(form="logit"):
    d = load()
    other = d[d.tech != "Generative AI"]
    techs = sorted(other.tech.unique())
    p = other.value.values / 100
    y = np.log(p / (1 - p)) if form == "logit" else p
    X = np.column_stack([(other.tech == t).astype(float) for t in techs] + [np.log1p(other.years_since_start.values)])
    coef, *_ = np.linalg.lstsq(X, y, rcond=None)
    a = dict(zip(techs, coef[:-1]))
    return {"form": form, "techs": techs, "a": a, "b": float(coef[-1]), "n": len(y),
            "ai_point": d[d.tech == "Generative AI"][["years_since_start", "value"]].values.tolist()}


def curve(f, anchor="mean"):
    if anchor == "mean":
        a0 = float(np.mean(list(f["a"].values())))
    else:  # through the generative AI point (2 years, 26.4 percent)
        s0, v0 = f["ai_point"][0]
        p0 = v0 / 100
        a0 = (np.log(p0 / (1 - p0)) if f["form"] == "logit" else p0) - f["b"] * np.log1p(s0)
    def P(s):
        z = a0 + f["b"] * np.log1p(np.asarray(s, float))
        return 1 / (1 + np.exp(-z)) if f["form"] == "logit" else z
    def A(s):
        s = np.asarray(s, float)
        return np.where(s >= HORIZON, 1.0, P(np.minimum(s, HORIZON)) / P(HORIZON))
    return A, P, a0


if __name__ == "__main__":
    f = fit()
    A, P, a0 = curve(f)
    print("fit:", {k: round(v, 4) for k, v in f["a"].items()}, "b =", round(f["b"], 4), "n =", f["n"])
    for s in [0, 2, 3, 5, 10, 13, 15, 20, 23, 30, 35]:
        print(f"  years {s:2d}: common share {100*P(s):5.1f}  A {A(s):.3f}")
