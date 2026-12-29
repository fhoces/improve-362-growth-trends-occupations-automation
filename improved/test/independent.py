"""An independent version of the selection and the sum, written apart from code/run_all.py.

Reads Table 2 with lxml (not pandas.read_html), joins the crosswalks with pandas merges, and sums
employment from a plain dict {year: {soc2000 code: jobs}}.
"""
import re

import lxml.html
import pandas as pd

CAPTION = "Table 2. Job trends for detailed occupations"


def table2_codes(article):
    doc = lxml.html.parse(article).getroot()
    tab = [t for t in doc.iter("table") if CAPTION in t.text_content()][0]
    out, panel = [], None
    for tr in tab.iter("tr"):
        cells = [c.text_content().strip() for c in tr if c.tag in ("td", "th")]
        if not cells:
            continue
        first = cells[0]
        if re.match(r"^[A-C]\.\s", first):
            panel = first[0]
        elif re.match(r"^\d\d-\d{4}", first) and not first.startswith("00-"):
            out.append((panel, re.findall(r"\d\d-\d{3}\d", first)))
    return out


def groups(article, x1018_path, x0010_path, merge=True):
    x = pd.read_excel(x1018_path, header=8, dtype=str).iloc[:, [0, 2]]
    x.columns = ["c10", "c18"]
    o = pd.read_csv(x0010_path, dtype=str).iloc[:, [0, 2]]
    o.columns = ["c00", "c10"]
    o = o.assign(c00=o.c00.str[:7], c10=o.c10.str[:7]).drop_duplicates()
    res = []
    for panel, codes in table2_codes(article):
        c10 = set()
        for c in codes:
            if c.endswith("0"):
                c10 |= {k for k in x.c10 if k.startswith(c[:6]) and not k.endswith("0")}
            else:
                c10.add(c)
        if merge:
            t = x.merge(pd.DataFrame({"c10": sorted(c10)}), on="c10").c18
            c10 |= set(x[x.c18.isin(t)].c10)
        c00 = set(o.merge(pd.DataFrame({"c10": sorted(c10)}), on="c10").c00) or c10
        res.append((panel, sorted(c00)))
    return res


def panel_pct(truth, grp, y0="1999", y1="2009"):
    s = {}
    for panel, c00 in grp:
        a = sum(truth[y0][c] for c in c00)
        b = sum(truth[y1][c] for c in c00)
        s.setdefault(panel, [0, 0])
        s[panel][0] += a
        s[panel][1] += b
    return {p: 100 * (b / a - 1) for p, (a, b) in s.items()}
