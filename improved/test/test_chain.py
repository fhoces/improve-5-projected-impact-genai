"""Tests of the chain on the real public inputs. Everything in the chain is deterministic (closed-form least
squares, no sampling, no optimizer), so no check can fail by chance: each tolerance only absorbs floating-point
rounding (1e-9) or the rounding of a printed value. Writes test/RESULT.txt (passed or failed per test)."""
import hashlib, json, pathlib, subprocess, sys
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(W / "code"))
import t1_adoption as t1, t2_tfp as t2

R = []
def check(name, cond):
    R.append(f"{'passed' if cond else 'FAILED'}  {name}")

# 1. inputs are the files recorded in SOURCES.tsv
src = pd.read_csv(W / "inputs/SOURCES.tsv", sep="\t")
ok = all(hashlib.sha256((W / f).read_bytes()).hexdigest() == h for f, h in zip(src.file, src.sha256))
check("every input matches its sha256 in inputs/SOURCES.tsv", ok)

# 2. choices.tsv is the frozen file (corrected reference only)
check("out/choices.tsv has the recorded hash", hashlib.sha256((W / "out/choices.tsv").read_bytes()).hexdigest()
      == "eba635850b2787ca2a566076d733682ac69ef44f9bd82ed35d9a0d95de187698")

# 3. the whole chain re-runs from the scripts and gives the same outputs
before = json.load(open(W / "out/main_output.json"))["levels"]
for s in ["e1_exposure.py", "e1b_label_variants.py", "e2_oews.py", "e3_shares.py", "t2_tfp.py"]:
    subprocess.run([sys.executable, "-I", str(W / "code" / s)], check=True, capture_output=True)
after = json.load(open(W / "out/main_output.json"))["levels"]
check("a second run of the chain gives the same three levels (to 1e-9)", all(abs(before[k] - after[k]) < 1e-9 for k in before))

# 4. block E against the page
E = json.load(open(W / "out/exposure_share.json"))["exposed_share_pct"]
check("exposed share of labor income rounds to the printed 40", round(E) == 40)
txt = (W / "out/checks_E.txt").read_text()
check("Table 1 with wage-income weights: at least 19 of 22 groups equal to one decimal",
      "weights wage income 2021-24: groups equal to one decimal 19 of 22" in txt)
line = [l for l in txt.split("\n") if l.startswith("consistency")][0]
a, b = [float(x.split()[0]) for x in (line.split("ours ")[1], line.split("(70, 95, 100): ")[1])]
check("employment-weighted mean of the authors' file equals the mean implied by Figure 1 (to 0.01)", abs(a - b) < 0.01)

# 5. adoption curve: closed form, saturates at 1 from year 35, rises
f = t1.fit(); A, P, _ = t1.curve(f)
s = np.arange(0, 60)
check("adoption rate rises, equals 1 at year 35 and after", np.all(np.diff(A(s)) >= -1e-12) and np.allclose(A(s[s >= 35]), 1))
X_b = f["b"]
f2 = t1.fit()
check("adoption fit is identical on a second call (closed form)", f2["b"] == X_b and f2["a"] == f["a"])

# 6. closed-form case of the TFP block: flat ramps, no boost, sums instead of products
p = dict(t2.FROZEN); p.update(E=40.0, I_end_at40=0.23 * 40, c1=0.25, boost=0.0, compound=False)
df = t2.run(p)
A_ = lambda y: float(A(np.array([y - 2022]))[0])
expected = 40.0 * 0.23 * 0.25 * 0.535 * (A_(2075) - A_(2024))
check("flat ramps, no boost, summed: level 2075 equals E x 0.23 x 0.25 x 0.535 x (A(2075) - A(2024)) to 1e-9",
      abs(df.level_pct.iloc[-1] - expected) < 1e-9)

# 7. sanity on printed values: compounding Figure 5 gives 1.553 and 2.947 (the triage's arithmetic)
sys.path.insert(0, str(W / "code")); import t4_checks as t4
fig5 = pd.Series(t4.FIG5, index=range(2025, 2061)); cum = 100 * (np.cumprod(1 + fig5 / 100) - 1)
check("compounding the printed Figure 5 gives 1.553 (2035) and 2.947 (2055) to three decimals",
      round(cum[2035], 3) == 1.553 and round(cum[2055], 3) == 2.947)

(W / "test/RESULT.txt").write_text("\n".join(R) + "\n")
print("\n".join(R))
sys.exit(0 if all(r.startswith("passed") for r in R) else 1)
