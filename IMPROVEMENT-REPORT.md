# Improvement report: The Projected Impact of Generative AI on Future Productivity Growth

| | |
|---|---|
| Study | The Projected Impact of Generative AI on Future Productivity Growth |
| Authors | Penn Wharton Budget Model, 2025 |
| Version used | Web page of 8 September 2025 and its supplementary data file |
| Census score before | 4 of 7: code not published (one processed input published) |
| Census score after | 5 of 7: the whole chain runs and does not match; marks "our code", "the authors' exposure file and public BLS data", "inputs as printed", "labor share from Acemoglu", "unstated paths chosen by us" |
| Date | 10 December 2026 |
| Done by | Claude Opus 5.5 (search, plan, code and checks), under the census project's improvement protocol |
| Cost | 6.36 dollars at list prices (search, plan, code and checks) |

## 1. Summary
The page projects that generative AI raises the level of total factor productivity and GDP by 1.5 percent by 2035,
nearly 3 by 2055 and 3.7 by 2075. The authors published the exposure of 784 occupations and no code. This repository
runs the whole chain from that file, BLS wage data and the values the page prints. The exposure step matches: 40.2
percent of labor income exposed against the printed 40. The projection does not: 1.39 by 2035, 3.82 by 2055 and 4.70
by 2075. The study moves from 4 to 5 of 7.

## 2. What the authors published
The exposure file and the page. See `original/README.md`.

## 3. What was improved
Scripts for each step: occupation employment and wage income from OEWS, the share of labor income exposed and Table 1,
the adoption curve fitted to the page's Figure 3 series, and the path of TFP growth and its level. A diagnostic script
rebuilds the exposure file from public task labels.

## 4. How it was checked

| Check | Ours | Page |
|---|---|---|
| Share of labor income exposed | 40.21 | 40 |
| Table 1, groups equal to one decimal | 19 of 22 | |
| Employment-weighted mean exposure, 2024 | 36.13 | 36.13 (from Figure 1) |
| **Level effect by 2035** | **1.394** | **1.5** |
| **Level effect by 2055** | **3.815** | **nearly 3 (2.947 from Figure 5)** |
| **Level effect by 2075** | **4.702** | **3.7** |
| Peak growth effect | 0.183 points in 2045 | 0.2 in 2032 |

The paths the page does not state were chosen and frozen before the first run (`improved/out/choices.sha256`). The
largest single cause of the miss is how the page's lasting 0.04 point boost enters: without it the levels are 1.14,
2.83 and 2.88. The public task labels do not reproduce the authors' exposure file (at most 49 of 784 values equal), so
the chain uses the authors' file. Ten tests pass; nothing in them is random. The census project ran the chain again from
this repository's copy: every output identical.

## 5. What it does not do
It does not match the headline. Figure 2 was not compared, and Figures 1 and 4 cannot be checked without the authors'
task labels, which are not published.

## 6. Choices the page does not state
All 21 in `improved/out/choices.tsv`. The main ones: the lasting boost scaled by adoption; both ramps ending in 2045;
a labor share of 0.535; the adoption fit (a logit on log years since introduction, normalised at 35 years); the 2023
OEWS year summed from state files.

## 7. How to get the data
All public; see the README and `improved/inputs/SOURCES.tsv`.

## 8. How to run it
`bash run_all.sh` from `improved/`.

## 9. Files
`original/README.md`: what the authors published. `improved/code/`: the scripts. `improved/out/`: our outputs, checks
and choices. `improved/test/`: the tests. `improved/inputs/SOURCES.tsv`: every input with its address and hash.
