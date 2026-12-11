"""Block E, step 2: OEWS employment and wage income by detailed occupation, May 2021 to May 2024.

National files exist on the disk for 2021, 2022 and 2024; 2023 is the sum of the state files (50 states and
DC; Puerto Rico, Guam and the Virgin Islands left out, as the national estimates leave them out). The state
sum is also computed for 2021, 2022 and 2024 to measure what the substitution costs.
Wage income of an occupation = TOT_EMP x A_MEAN. Where A_MEAN is missing and H_MEAN is not (occupations
paid by the hour with no annual wage, TXT line 380), A_MEAN = H_MEAN x 2080 (the page uses ACS hours,
not on the disk; a choice in out/choices.tsv). Cells with "*", "**" or "#" are missing.
Output: out/oews_occ_year.csv (year, soc, source, emp, a_mean, wage_income, hourly_imputed).
"""
import pathlib
import numpy as np, pandas as pd

W = pathlib.Path(__file__).resolve().parent.parent
O = W / "inputs/oews"
HOURS = 2080
TERRITORIES = {"PR", "GU", "VI"}
COLS = ["AREA_TYPE", "PRIM_STATE", "O_GROUP", "OCC_CODE", "TOT_EMP", "A_MEAN", "H_MEAN"]


def num(s):
    return pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")


def tidy(d):
    d = d[d["O_GROUP"].astype(str).str.lower() == "detailed"].copy()
    d["emp"] = num(d["TOT_EMP"])
    a, h = num(d["A_MEAN"]), num(d["H_MEAN"])
    d["hourly_imputed"] = a.isna() & h.notna()
    d["a_mean"] = a.where(a.notna(), h * HOURS)
    d["wage_income"] = d["emp"] * d["a_mean"]
    return d


def national(year):
    f = O / (f"national_M{year}_dl.csv" if year == 2024 else f"national_M{year}_dl.xlsx")
    d = pd.read_csv(f, usecols=COLS) if f.suffix == ".csv" else pd.read_excel(f, usecols=COLS)
    d = tidy(d)
    return pd.DataFrame({"year": year, "soc": d["OCC_CODE"].astype(str), "source": "national",
                         "emp": d["emp"], "a_mean": d["a_mean"], "wage_income": d["wage_income"],
                         "hourly_imputed": d["hourly_imputed"]})


def state_sum(year):
    d = pd.read_excel(O / f"state_M{year}_dl.xlsx", usecols=COLS)
    d = d[(d["AREA_TYPE"] == 2) & ~d["PRIM_STATE"].isin(TERRITORIES)]
    d = tidy(d)
    g = d.groupby(d["OCC_CODE"].astype(str)).agg(emp=("emp", "sum"), wage_income=("wage_income", "sum"),
                                                 hourly_imputed=("hourly_imputed", "any"))
    g["a_mean"] = g["wage_income"] / g["emp"]
    g = g.reset_index().rename(columns={"OCC_CODE": "soc"})
    g.insert(0, "year", year)
    g.insert(2, "source", "state_sum")
    return g[["year", "soc", "source", "emp", "a_mean", "wage_income", "hourly_imputed"]]


def main():
    parts = [national(y) for y in (2021, 2022, 2024)] + [state_sum(y) for y in (2021, 2022, 2023, 2024)]
    out = pd.concat(parts, ignore_index=True)
    out.to_csv(W / "out/oews_occ_year.csv", index=False)
    s = out.groupby(["year", "source"]).agg(n=("soc", "size"), emp=("emp", "sum"), wi=("wage_income", "sum"),
                                           imputed=("hourly_imputed", "sum"))
    print(s.to_string())
    L = []
    for y in (2021, 2022, 2024):
        n, st = s.loc[(y, "national")], s.loc[(y, "state_sum")]
        L.append(f"OEWS {y}, state sum against national: employment {st.emp:,.0f} against {n.emp:,.0f} ({100*(st.emp/n.emp-1):+.2f} percent); "
                 f"wage income {st.wi/1e12:.4f} against {n.wi/1e12:.4f} trillion ({100*(st.wi/n.wi-1):+.2f} percent)")
    (W / "out/oews_state_vs_national.txt").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
