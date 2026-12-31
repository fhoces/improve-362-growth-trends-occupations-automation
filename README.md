# Improvement of "Growth trends for selected occupations considered at risk from automation" (Handel, 2022)

Monthly Labor Review, U.S. Bureau of Labor Statistics, July 2022, https://doi.org/10.21916/mlr.2022.21.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

**Level since 31 December 2026.** The study as published: 2 of 6. With this improvement: 3 of 6. The level with this improvement went from 5 to 3: the article compares three periods, and this code computes the first one only, which cannot carry the score. See the note of that date at the end of the report.

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the article
by the census project, that rebuilds the 1999 to 2009 column of Tables 2 and 3 from the agency's public employment files, with tests on made-up
files. Everything is in `improved/`. It holds none of the article's text and no input data.

## Where to get the original materials

- **The article**: https://www.bls.gov/opub/mlr/2022/article/growth-trends-for-selected-occupations-considered-at-risk-from-automation.htm.
  The code reads the occupation codes and panels from Table 2 of this page. Save the page as `inputs/article/mlr-2022-handel.html`.
  The author published no code and no data files. Section 2 of the report lists the places searched.
- **OEWS national estimates, 1999 and May 2009** (public): https://www.bls.gov/oes/special-requests/oes99nat.zip and
  https://www.bls.gov/oes/special-requests/oesm09nat.zip, listed at https://www.bls.gov/oes/tables.htm. The site refuses automated downloads:
  download them in a browser into `inputs/oews/`.
- **SOC 2010 to SOC 2018 crosswalk** (public, BLS): https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx, into `inputs/crosswalk/`.
- **O*NET-SOC 2009 to 2010 crosswalk** (public): https://www.onetcenter.org/taxonomy/2010/walk/2009_to_2010_Crosswalk.csv?fmt=csv, saved as
  `inputs/crosswalk/onet_2009_to_2010_crosswalk.csv`.

The hashes of the copies used are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with pandas, openpyxl, xlrd, lxml and xlwt. From `improved/`, with the files above in an inputs folder:

    python3 code/run_all.py <inputs folder>                 # writes out/result_1999_2009.txt and out/occupations_1999_2009.tsv
    python3 test/test_all.py <inputs folder> <output folder>  # made-up files, planted errors, writes checks.txt

Every open choice is a switch in `improved/code/settings.py`, listed with its place in the article in `improved/out/choices.tsv`.
