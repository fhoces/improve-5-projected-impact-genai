# Code for "The Projected Impact of Generative AI on Future Productivity Growth" (Penn Wharton Budget Model, 2025)

The authors published one input, the exposure of 784 occupations to automation by generative AI
(supp_exposure_by_occupation.csv), and no code. This folder holds code written from the page that runs the
whole chain to the headline (the level of TFP and GDP 1.5 percent higher by 2035, nearly 3 by 2055, 3.7 by
2075) from public data and values printed on the page. Plan: improve/plans/5.md in the census project.

## How to run

    bash run_all.sh

Python 3 with pandas, numpy and openpyxl. About 30 seconds (the OEWS workbooks). Nothing is random.

## Scripts, in order

- code/e1_exposure.py: rebuilds occupation exposure from the public task labels of Eloundou et al. (midpoint
  rule of the page: T0 and T1 = 0, T2 = 70, T3 = 95, T4 = 100, mean over tasks) and sets it beside the
  authors' file. The public labels do not reproduce the authors' file (49 of 772 values equal), so this is a
  diagnostic; the chain uses the authors' file. Output out/exposure_rebuilt.csv.
- code/e1b_label_variants.py: further variants of that rebuild (O*NET 24.3 and 26.3 task lists, importance and
  relevance weights). Output out/exposure_rebuild_check.txt.
- code/e2_oews.py: OEWS employment and wage income by detailed occupation, May 2021 to May 2024 (national files
  for 2021, 2022, 2024; 2023 summed over the 50 states and DC). Output out/oews_occ_year.csv and
  out/oews_state_vs_national.txt (the gap of the state sum in the years with both).
- code/e3_shares.py: the share of labor income exposed (wage income 2021 to 2024), Table 1, Figures 1 and 4 and
  the Table A1 variants against the page. Switches: --years all_state (state sums for every year),
  --residuals zero (OEWS "all other" codes counted at zero exposure). Output out/checks_E.txt and
  out/exposure_share.json.
- code/t1_adoption.py: the adoption curve, closed-form OLS of logit(share) on technology dummies and
  log(1 + years) over the four at-work series of Figure 3, normalised to 1 at 35 years.
- code/t2_tfp.py: the TFP path, L(t) = impacted share x labor cost savings x labor share x adoption, plus the
  lasting 0.04 pp boost, compounded from 2025 to 2075. The run with no switch is the frozen run (the verdict);
  --set key=value runs a diagnostic. Output out/tfp_path.csv and out/main_output.json.
- code/t3_diagnostics.py: one unstated choice changed at a time. Output out/diagnostics.csv.
- code/t4_checks.py: out/checks.txt, every pair of numbers with its verdict.
- test/test_chain.py: ten tests on the real inputs; output test/RESULT.txt. No test can fail by chance: the
  chain has no sampling and no optimizer, and tolerances only absorb floating-point or printed rounding.

## Inputs (inputs/, hashes in inputs/SOURCES.tsv)

- supp_exposure_by_occupation.csv: the authors' file, public, https://budgetmodel.wharton.upenn.edu/legacy/csv/supp_exposure_by_occupation.csv
- automation_gpt4_human_labels.tsv: Eloundou, Manning, Mishkin and Rock, "GPTs are GPTs", public GitHub
  repository (openai/GPTs-are-GPTs), data/ folder.
- oews/: BLS Occupational Employment and Wage Statistics, May files, public at https://www.bls.gov/oes/tables.htm
  (national files national_M2021_dl.xlsx, national_M2022_dl.xlsx, national_M2024_dl.csv; state files
  state_M2021 to state_M2024). bls.gov refuses scripts: the state files were downloaded in a browser; the
  national 2021 and 2022 files come from the replication package of Acemoglu (2024); the national 2024 file is
  a CSV copy from a third party's public repository, checked against the state files.
- figure3_adoption.tsv: the chart data of the page's Figure 3, as printed in the page's HTML.
- onet/: O*NET task statements (releases 24.3 and 26.3) and task ratings (24.3), public at
  https://www.onetcenter.org/database.html; used only by the diagnostic e1b_label_variants.py.

## Every choice the page does not settle

out/choices.tsv (21 choices: options, what was chosen, why, the line of the page). It was hashed before the first
run of the TFP block (out/choices.sha256); the verdict comes from that frozen run only.

## Result in short

The exposure block matches the page: 40.21 percent of labor income exposed against the printed 40, and the
wage-income weighting reproduces 19 of the 22 values of Table 1 to one decimal. The TFP block runs to the
headline and misses it: 1.394 by 2035, 3.815 by 2055, 4.702 by 2075 against 1.5, nearly 3 and 3.7. The page
does not state the paths of the cost savings and the impacted share, the labor share of exposed tasks, the
adoption fit, or how the lasting sectoral boost builds up; out/diagnostics.csv shows what each of these does.
