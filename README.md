# Improvement of "The Projected Impact of Generative AI on Future Productivity Growth" (Penn Wharton Budget Model)

Web page of 8 September 2025.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds the code of one improvement made by the census of quantitative analyses of AI and the US economy.
It was carried out on 10 December 2026. It holds code and our outputs, and no input data.

## What is original and what is improved

| Folder | What it holds | Who wrote it |
|---|---|---|
| `original/` | A README: the authors published one processed input and no code | (nothing of the authors' to copy) |
| `improved/` | Python code for the whole chain from the authors' exposure file, BLS wage data and the values printed on the page to the projected level of TFP and GDP in 2035, 2055 and 2075; our outputs; the checks; the list of choices; tests | the census project |

## How to get the data

All inputs are public; their addresses and hashes are in `improved/inputs/SOURCES.tsv`:

- `supp_exposure_by_occupation.csv`, from the Penn Wharton page;
- BLS OEWS national files for May 2021, 2022 and 2024 and state files for May 2023 (bls.gov refuses scripts: download
  them in a browser);
- O*NET task lists and the task labels of Eloundou and others (only for a diagnostic rebuild of the exposure file).

## Running

Python 3 with pandas, numpy and openpyxl. Put the inputs in `improved/inputs/` as listed, then `bash run_all.sh` from
`improved/` (about 30 seconds; nothing is random). The census project ran the whole chain again from this repository's
copy: every output file came out byte-identical.
