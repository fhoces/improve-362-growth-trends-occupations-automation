# Handel (2022), Tables 2 and 3, 1999 to 2009: code written from the article

What was done and what it found: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/run_all.py`: reads the codes and panels of Table 2 from the article page, maps them through the two crosswalks, and sums the employment of
  the OEWS national files of 1999 and May 2009 by panel; also the all-occupations row in each form. Stops with a message when an input is missing.
- `code/settings.py`: every choice the article leaves open, as a named switch.
- `test/make_fake.py`, `test/independent.py`, `test/test_all.py`: made-up files shaped like the two agency files, a version of the selection and
  the sum written apart, and the checks, with planted errors that must be caught.
- `out/`: the result on the agency's files, the employment of each selected occupation, the checks and the list of choices.
- `inputs/SOURCES.tsv`: the address and hash of every input. The inputs themselves are not included; the top README says where to get them.
