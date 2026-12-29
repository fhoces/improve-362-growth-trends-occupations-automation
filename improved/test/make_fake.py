"""Made-up OEWS national files shaped like the 1999 and May 2009 releases. Never real data.

Usage: python3 test/make_fake.py <real inputs folder> <fake inputs folder> [seed]
Copies the article page and the crosswalks, writes oews/oes99nat.zip and oews/oesm09nat.zip,
and truth.json (the made-up employment by code) for the independent check.
1999 shape (as the real file, seen after the fetch): title lines above the header, lower-case columns, a group column
("major", blank for detailed), NO 00-0000 row, NO residual "all other" rows (codes ending in 9; they stay inside the major
rows), and the broad row 27-3020 printed in place of its detailed codes 27-3021 and 27-3022.
2009 shape: header on the first line, upper-case columns, GROUP column ("total", "major", blank for detailed).
Some detailed occupations exist in one year only; some unselected cells are suppressed ("**").
"""
import io
import json
import os
import shutil
import sys
import zipfile

import numpy as np
import pandas as pd
import xlwt

real, fake = sys.argv[1], sys.argv[2]
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 362
rng = np.random.default_rng(seed)
for sub in ("article", "crosswalk", "oews"):
    os.makedirs(os.path.join(fake, sub), exist_ok=True)
for f in ("article/mlr-2022-handel.html", "crosswalk/soc_2010_to_2018_crosswalk.xlsx",
          "crosswalk/onet_2009_to_2010_crosswalk.csv"):
    shutil.copy(os.path.join(real, f), os.path.join(fake, f))

x = pd.read_csv(os.path.join(real, "crosswalk/onet_2009_to_2010_crosswalk.csv"), dtype=str)
codes = sorted(set(x.iloc[:, 0].str[:7]))
codes = [c for c in codes if not c.endswith("0")]
# codes of Table 2 (both readings) are always present and never suppressed
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import independent  # noqa: E402
keep = set()
for merge in (True, False):
    for _, c00 in independent.groups(os.path.join(real, "article/mlr-2022-handel.html"),
                                     os.path.join(real, "crosswalk/soc_2010_to_2018_crosswalk.xlsx"),
                                     os.path.join(real, "crosswalk/onet_2009_to_2010_crosswalk.csv"), merge):
        keep |= set(c00)

base = {c: rng.lognormal(11.1, 1.3) for c in codes}
truth = {}
for y in (1999, 2009):
    emp = {}
    for c in codes:
        if c not in keep and rng.random() < 0.03:   # occupation absent this year
            continue
        v = base[c] * (1 + rng.normal(0.08, 0.15)) if y == 2009 else base[c]
        emp[c] = int(round(v, -1))
    truth[y] = emp

BROAD99 = {"27-3021": "27-3020", "27-3022": "27-3020"}  # 1999: printed only as this broad row


def frame(y):
    emp = truth[y]
    rows = []
    majors = sorted(set(c[:2] for c in emp))
    total = sum(emp.values())
    if y != 1999:
        rows.append(("00-0000", "All Occupations", "total", total))
    for m in majors:
        rows.append((f"{m}-0000", f"Major group {m}", "major", sum(v for c, v in emp.items() if c[:2] == m)))
        shown = {}
        for c in sorted(c for c in emp if c[:2] == m):
            if y == 1999 and c.endswith("9") and c not in keep:
                continue  # residual "all other" row: not printed in 1999, still inside its major row
            k = BROAD99.get(c, c) if y == 1999 else c
            shown[k] = shown.get(k, 0) + emp[c]
        for k in sorted(shown):
            rows.append((k, f"Occupation {k}", "", shown[k]))
    d = pd.DataFrame(rows, columns=["code", "title", "group", "emp"])
    d["emp_out"] = d.emp.astype(object)
    sup = (d.group == "") & ~d.code.isin(keep | set(BROAD99.values())) & (rng.random(len(d)) < 0.02)
    d.loc[sup, "emp_out"] = "**"
    d["prse"] = np.round(rng.uniform(0.5, 9, len(d)), 1)
    d["h_mean"] = np.round(rng.uniform(8, 60, len(d)), 2)
    d["a_mean"] = (d.h_mean * 2080).round(0)
    return d

def write_xls(sheet_rows, path_in_zip, zpath):
    wb = xlwt.Workbook()
    ws = wb.add_sheet("national")
    for i, r in enumerate(sheet_rows):
        for j, v in enumerate(r):
            ws.write(i, j, v)
    buf = io.BytesIO()
    wb.save(buf)
    with zipfile.ZipFile(zpath, "w") as z:
        z.writestr(path_in_zip, buf.getvalue())
        z.writestr("field_descriptions.xls", b"not the table")

d = frame(1999)
rows = [["National Cross-Industry Estimates, 1999 (made-up)"], [""],
        ["occ_code", "occ_title", "group", "tot_emp", "emp_prse", "h_mean", "a_mean"]]
rows += [[r.code, r.title, r.group, r.emp_out, r.prse, r.h_mean, r.a_mean] for r in d.itertuples()]
write_xls(rows, "national_1999_dl.xls", os.path.join(fake, "oews/oes99nat.zip"))

d = frame(2009)
rows = [["OCC_CODE", "OCC_TITLE", "GROUP", "TOT_EMP", "EMP_PRSE", "H_MEAN", "A_MEAN"]]
rows += [[r.code, r.title, r.group, r.emp_out, r.prse, r.h_mean, r.a_mean] for r in d.itertuples()]
write_xls(rows, "national_dl.xls", os.path.join(fake, "oews/oesm09nat.zip"))

with open(os.path.join(fake, "truth.json"), "w") as f:
    json.dump({str(k): v for k, v in truth.items()}, f)
print(f"made-up inputs in {fake}: {len(truth[1999])} and {len(truth[2009])} detailed occupations")
