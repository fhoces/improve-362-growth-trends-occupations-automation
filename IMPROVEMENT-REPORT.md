# Improvement report: Growth trends for occupations at risk from automation

| | |
|---|---|
| Study | Growth trends for selected occupations considered at risk from automation |
| Authors | Michael J. Handel, 2022 |
| Version used | Monthly Labor Review, July 2022, web article, https://doi.org/10.21916/mlr.2022.21 |
| Census score before | 2 of 6: method described with no materials; the author published no code or data; how occupation codes of 2000, 2010 and 2018 were matched is not stated |
| Census score after | 3 of 6 since 31 December 2026: the article compares three periods and this code computes the first only, which cannot carry the score; mark "form chosen after the miss". Before that date: 5 of 6: code written by the census project from the article, run on the agency's public files; panel A matches; the all-occupations row matches only in a form chosen after the frozen form missed; mark "form chosen after the miss" |
| Date | 28 December 2026 (code); 29 December 2026 (run on the agency's files, second check) |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 5.11 dollars at API list prices: 2.60 for the searches, the code and its checks and 2.51 for the second check and this repository |

## 1. Summary
The article tabulates employment of 27 occupations named in writings on automation, from public files of the U.S. Bureau of Labor Statistics, but no code or worked files were published, and the matching of occupation codes across three versions of the classification is not stated. This repository adds code that reads the occupation list and panels from the article's Table 2, matches the codes through two public crosswalks, and computes the 1999 to 2009 column of Tables 2 and 3 from the agency's national employment files. On the agency's files, panel A grows 10.40 percent (10,429.2 to 11,514.0 thousand jobs), as printed (10.4; 10,429.3 to 11,514.1), and each of its ten rows equals Table 2. The all-occupations row (printed 10.5) misses in the form fixed before the run: the 1999 file has no total row, and the sum of its major groups gives 2.65 percent. The sum of the detailed rows of each file gives 10.48 percent and the printed levels within 0.05 percent, but that form was chosen after the miss. The 1999 file prints no residual "all other" rows (about 9.0 million jobs), while the 2009 file does.

## 2. What the author published
The article only. It names its data sources (the Occupational Employment and Wage Statistics program for 1999 to 2009, and the projections files for 2008 to 2018 and 2019 to 2029), prints the occupation codes in Table 2, and prints employment levels (Table 2) and changes (Table 3). No code, data file or supplement is linked from the article page. Searches by the census project: November and December 2026 (GitHub, Zenodo, OSF, Harvard Dataverse, Crossref, a web search; nothing found), and on 28 December 2026 two GitHub repository searches by title and author words and a DataCite search: nothing found.

## 3. What was improved
`improved/code/run_all.py` rebuilds the 1999 to 2009 column. It reads the occupation codes and the panels from Table 2 of the article page itself, so no list is typed in the code. Each printed code stands for the codes of the 2010 classification that map into the same occupation of the 2018 classification, because the titles printed are those of 2018 (for example "Fast food and counter workers", which joins two occupations of 2010). Codes of 2010 are taken back to codes of 2000, the classification of the 1999 and 2009 files, with the O*NET crosswalk. The code sums employment by panel in each year and gives the percent change of the sum, for panel A (the headline, 10.4 percent in the article), panel B and all occupations (10.5 percent in the article). Where a file prints only a broad occupation in place of its detailed ones (1999: news analysts and reporters), the broad row stands for them, as the article's own 1999 value shows.

`improved/code/settings.py` holds every open choice as a named switch. `improved/test/` holds a generator of made-up files shaped like the two agency files, an independent version of the selection and the sum, and the tests.

## 4. How it was checked
On made-up files: our code and the independent version agree for panel A, panel B and all occupations (to 0.006 percentage points). The last step, applied to the employment levels printed in Table 2 (read from the article page), gives the percent changes printed in Table 3: 10.4 for panel A and 10.5 for all occupations. Five planted errors were each caught: the merge of 2018 left out, the mean of growth rates in place of the growth of the sum, codes of 2010 looked up in files of 2000, the years swapped, and the 2009 file read for both years. A run from a clean copy gave the same checks.

On the agency's files (fetched in a browser on 29 December 2026), the first runs stopped twice before any sum: the 1999 file prints the broad row 27-3020 in place of 27-3021 and 27-3022 (panel B), and it has no 00-0000 row. Two switches were set and recorded before any result: the broad row stands in (`BROAD_FALLBACK`), and all occupations in 1999 are the sum of the 22 major rows, a stand-in tested on the May 2009 file, where it equals the total row (`ALL_OCC`). Results:

| | 1999 | 2009 | percent change | printed |
|---|---|---|---|---|
| Panel A (headline) | 10,429.2 | 11,514.0 | 10.40 | 10,429.3; 11,514.1; 10.4 |
| All occupations, frozen form (major rows) | 127,274.0 | 130,647.6 | 2.65 | 118,201; 130,580; 10.5 |
| All occupations, sum of all detailed rows (chosen after the miss) | 118,253.4 | 130,647.7 | 10.48 | as above |
| All occupations, detailed rows present in both years | 117,723.1 | 123,073.2 | 4.54 | as above |
| Panel B (side number) | 15,201.1 | 16,287.8 | 7.15 | 15,123.0; 16,197.9; 7.1 |

The rule fixed before the run asks for panel A, the all-occupations row and the sign of their difference together. Panel A matches. The frozen all-occupations form misses (its 1999 level is 7.7 percent above the printed one), and the difference is +7.75 points, not negative. The sum of the detailed rows gives every printed number (10.5, both levels within 0.05 percent, the sign), and no other usual reading does; under the project's rule a form found after a miss raises the level from 4 to 5 with the mark "form chosen after the miss" (the level is 3 since 31 December 2026, for another reason: see the note of that date). In the 1999 file the major rows exceed the detailed rows by 9,020.6 thousand jobs, the residual "all other" occupations the file does not print (its own note says so); in 2009 the gap is zero.

Panel B: our 23-2011 adds 23-2092 through the crosswalk, which the printed rows do not do; without it our panel B equals the sum of the printed rows (15,175.1 and 16,255.3), which lie 52.1 and 57.4 thousand above the printed subtotals. Both forms give 7.1.

A second check by a new agent (29 December 2026) computed panel A and the four all-occupations forms on its own from the article and the two files, with the same numbers. It found that the made-up 1999 file did not look like the real one (it had a total row, no group column and no broad row), so the two switches above were never tested. The generator now makes the 1999 file as the real one is, and two more planted errors are caught: the broad-row fallback switched off, and all occupations in 1999 taken from the detailed rows. All 13 checks pass, and no number of the real run moved.

## 5. What it does not do
It does not rebuild the projections columns (2008, 2018 projected, 2018, 2019, 2029 projected) or their percent changes (8.7, 13.9 and 5.8 for panel A). The article says the 2008 to 2018 projections file holds actual employment for 2018; the agency's 2008 to 2018 archive holds 2008 and projected 2018 only (150,931.7 and 166,205.6 thousand for all occupations), so the source of the actual 2018 column is not known. It does not test how the occupations were chosen from the four works the article cites: the list is taken as printed.

## 6. Choices the paper does not state
Which codes a printed code stands for: the 2018 grouping (default) or the printed code alone. How codes of 2000 are matched to 2010: the O*NET crosswalk. The broad welders code: all its detailed codes. A detailed code missing where a file prints only its broad row: the broad row stands in. The "All occupations" row: the total row where the file prints it, else the sum of the major rows (default); the sum of detailed occupations present in both years (a sensitivity); and, printed apart, the sum of all detailed rows, chosen after the miss. The article's phrase "that can be followed consistently" belongs to Table 1 (669 occupations, 1999 to 2018), not to this row. Each is listed with its place in the paper in `improved/out/choices.tsv`.

## 7. How to get the data
The U.S. Bureau of Labor Statistics publishes the national employment files at https://www.bls.gov/oes/tables.htm: the 1999 national file (oes99nat.zip) and the May 2009 national file (oesm09nat.zip). The files are at https://www.bls.gov/oes/special-requests/oes99nat.zip and https://www.bls.gov/oes/special-requests/oesm09nat.zip. The site refuses automated downloads, so a person must download them in a browser and place them in `inputs/oews/`. The crosswalk of the 2010 and 2018 classifications is published by the same agency (https://www.bls.gov/soc/2018/soc_2010_to_2018_crosswalk.xlsx); the O*NET crosswalk is at https://www.onetcenter.org/taxonomy/2010/walk/2009_to_2010_Crosswalk.csv. The article page is at the address above. The repository holds no data.

## 8. How to run it
Python 3.11 with pandas, openpyxl, xlrd (for the agency's .xls files) and lxml; xlwt for the made-up files of the tests.
From the folder `improved/`: `python3 code/run_all.py <inputs folder>` writes `out/result_1999_2009.txt` and `out/occupations_1999_2009.tsv`. It stops with a message when an input is missing.
`python3 test/test_all.py <inputs folder> <output folder>` makes the made-up files and runs all checks.

## 9. Files
`improved/code/`: the code and its settings. `improved/test/`: the made-up file generator, the independent version and the tests. `improved/out/`: the result on the agency's files, the employment of each selected occupation, the checks and the list of choices. `improved/inputs/SOURCES.tsv`: the address and hash of every input. No data file is included.

## Note of 31 December 2026: the level of the study

Some levels of the census changed on this date, after a second assessment of its studies. Nothing in the code or the results of this repository changed. The level with this improvement went from 5 to 3: the article compares three periods, and this code computes the first one only, which cannot carry the score. The numbers for 1999 to 2009 have not changed. The columns for 2008 to 2018 and for 2019 to 2029, and so the comparison of the three periods, are not rebuilt (section 5).

31 December 2026: as published 2 of 6, unchanged; with this improvement 5 to 3 of 6.
