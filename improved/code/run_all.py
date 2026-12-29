"""Rebuild the 1999-2009 column of Tables 2 and 3 of Handel (2022) from the OEWS national files.

Usage: python3 code/run_all.py <inputs folder> [<output folder>]
The output folder defaults to out/ beside code/. Settings: code/settings.py.
"""
import io
import os
import re
import sys
import zipfile

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import settings as S  # noqa: E402

CODE_RE = re.compile(r"\d\d-\d{4}")
FALLBACKS = []  # uses of S.BROAD_FALLBACK, printed in the result
ALLOCC_NOTES = []  # how the all-occupations row was made, printed in the result


def need(path):
    if not os.path.exists(path):
        sys.exit(f"STOP: input missing: {path}\nSee inputs/SOURCES.tsv for where to get it.")
    return path


# ---------- Table 2 of the article: codes and panels ----------
def read_table2(article):
    t = pd.read_html(need(article), match=S.TABLE2_CAPTION)[0]
    rows, panel = [], None
    for code_cell, title in t.iloc[:, :2].astype(str).values:
        m = re.match(r"^([A-Z])\.\s", code_cell)
        if m:
            panel = m.group(1)
            continue
        codes = CODE_RE.findall(code_cell)
        # occupation rows start with a code; notes, subtotals and the 00-0000 row are skipped
        if not re.match(r"^\d\d-\d{4}", code_cell) or code_cell.startswith("00-0000"):
            continue
        # a broad code (ends in 0, marked by note 2) stands for its detailed codes
        rows.append({"panel": panel, "printed": ", ".join(codes), "title": title, "codes": codes})
    if not rows:
        sys.exit("STOP: Table 2 not found or empty in the article page")
    return rows


# ---------- crosswalks ----------
def read_x1018(path):
    x = pd.read_excel(need(path), header=None, dtype=str)
    hdr = x.index[x.iloc[:, 0].astype(str).str.strip() == "2010 SOC Code"][0]
    x = x.iloc[hdr + 1:, :4]
    x.columns = ["c10", "t10", "c18", "t18"]
    return x.dropna(subset=["c10", "c18"])


def read_x0010(path):
    x = pd.read_csv(need(path), dtype=str)
    x = pd.DataFrame({"c00": x.iloc[:, 0].str[:7], "c10": x.iloc[:, 2].str[:7]})
    return x.drop_duplicates()


def soc2010_group(code, x1018, rule):
    """SOC 2010 detailed codes a printed code stands for."""
    if code.endswith("0"):  # broad code: its detailed codes
        base = sorted(c for c in x1018.c10.unique() if c[:6] == code[:6] and not c.endswith("0"))
    else:
        base = [code]
    if rule == "printed_code_only":
        return base
    if rule != "soc2018_group":
        sys.exit(f"STOP: unknown SOC_GROUP_RULE {rule}")
    t18 = set(x1018.loc[x1018.c10.isin(base), "c18"])
    return sorted(set(x1018.loc[x1018.c18.isin(t18), "c10"]) | set(base))


def soc2000_codes(c10s, x0010):
    out = sorted(set(x0010.loc[x0010.c10.isin(c10s), "c00"]))
    return out or sorted(c10s)


# ---------- OEWS national file ----------
def _sheet_bytes(path):
    if path.lower().endswith(".zip"):
        with zipfile.ZipFile(path) as z:
            names = [n for n in z.namelist() if n.lower().endswith((".xls", ".xlsx", ".csv"))]
            nat = [n for n in names if "nat" in os.path.basename(n).lower()] or names
            if len(nat) != 1:
                sys.exit(f"STOP: cannot tell which sheet in {path} is the national table: {names}")
            return nat[0], z.read(nat[0])
    with open(path, "rb") as f:
        return path, f.read()


def read_oews(path):
    name, raw = _sheet_bytes(need(path))
    if name.lower().endswith(".csv"):
        x = pd.read_csv(io.BytesIO(raw), header=None, dtype=str)
    else:
        x = pd.read_excel(io.BytesIO(raw), header=None, dtype=str)
    low = x.apply(lambda c: c.astype(str).str.strip().str.lower())
    hits = [i for i in range(min(len(x), 50)) if "occ_code" in set(low.iloc[i])]
    if not hits:
        sys.exit(f"STOP: no OCC_CODE header in {name}")
    h = hits[0]
    x = x.iloc[h + 1:].copy()
    x.columns = list(low.iloc[h])
    if "tot_emp" not in x.columns:
        sys.exit(f"STOP: no TOT_EMP column in {name}")
    grp = "occ_group" if "occ_group" in x.columns else ("group" if "group" in x.columns else None)
    d = pd.DataFrame({
        "code": x["occ_code"].astype(str).str.strip(),
        "group": x[grp].astype(str).str.strip().str.lower() if grp else "",
        "emp": pd.to_numeric(x["tot_emp"].astype(str).str.replace(",", "").str.strip(), errors="coerce"),
    })
    d = d[d.code.str.match(r"^\d\d-\d{4}$")]
    if d.code.duplicated().any():
        sys.exit(f"STOP: duplicate occupation codes in {name}")
    return d.set_index("code")


def is_detailed(d):
    aggregate = d.group.isin(["total", "major", "minor", "broad"]) | d.index.str.endswith("0000")
    return ~aggregate


# ---------- the computation ----------
def compute(inputs):
    p = lambda k: os.path.join(inputs, k)  # noqa: E731
    t2 = read_table2(p(S.ARTICLE))
    x1018 = read_x1018(p(S.XWALK_2010_2018))
    x0010 = read_x0010(p(S.XWALK_2000_2010))
    oews = {y: read_oews(p(f)) for y, f in S.OEWS.items()}
    y0, y1 = sorted(oews)

    occ = []
    for r in t2:
        c10 = sorted(set(c for code in r["codes"] for c in soc2010_group(code, x1018, S.SOC_GROUP_RULE)))
        c00 = soc2000_codes(c10, x0010)
        row = {"panel": r["panel"], "printed": r["printed"], "title": r["title"], "soc2000_used": " ".join(c00)}
        for y in (y0, y1):
            d = oews[y]
            miss = [c for c in c00 if c not in d.index or pd.isna(d.at[c, "emp"])]
            use = [c for c in c00 if c not in miss]
            if miss and S.BROAD_FALLBACK:
                broad = {c[:6] + "0" for c in miss}
                b = broad.pop() if len(broad) == 1 else None
                kids = [c for c in d.index if c[:6] == (b or "")[:6] and c != b]
                if b and b in d.index and not pd.isna(d.at[b, "emp"]) and not kids:
                    FALLBACKS.append(f"{y}: {miss} taken from the broad row {b} ({r['title']})")
                    use, miss = use + [b], []
            if miss:
                sys.exit(f"STOP: {y} file lacks a value for {miss} ({r['title']})")
            row[f"emp{y}"] = d.loc[use, "emp"].sum() / 1000.0
        occ.append(row)
    occ = pd.DataFrame(occ)
    occ["pct"] = 100 * (occ[f"emp{y1}"] / occ[f"emp{y0}"] - 1)

    sub = occ.groupby("panel")[[f"emp{y0}", f"emp{y1}"]].sum()
    sub["pct"] = 100 * (sub[f"emp{y1}"] / sub[f"emp{y0}"] - 1)

    def major_sum(d):
        return d[d.index.str.endswith("0000") & (d.index != "00-0000")].emp.sum()  # major groups by code

    if S.ALL_OCC == "total_row":
        tot = {y: oews[y].at["00-0000", "emp"] / 1000.0 for y in (y0, y1)}
    elif S.ALL_OCC == "total_row_or_major_sum":
        for y in (y0, y1):  # test the stand-in on every file that prints its total row
            d = oews[y]
            if "00-0000" in d.index:
                gap = major_sum(d) / d.at["00-0000", "emp"] - 1
                ALLOCC_NOTES.append(f"{y}: sum of major rows / row 00-0000 - 1 = {100*gap:.4f} percent")
                if abs(gap) > 0.001:
                    sys.exit(f"STOP: in {y} the major rows do not add to the total row ({100*gap:.3f} percent)")
        tot = {}
        for y in (y0, y1):
            d = oews[y]
            if "00-0000" in d.index:
                tot[y] = d.at["00-0000", "emp"] / 1000.0
            else:
                tot[y] = major_sum(d) / 1000.0
                ALLOCC_NOTES.append(f"{y}: no row 00-0000; all occupations = sum of {int((d.index.str.endswith('0000') & (d.index != '00-0000')).sum())} major rows")
        det = {y: oews[y][is_detailed(oews[y])].emp.dropna() for y in (y0, y1)}
        common = det[y0].index.intersection(det[y1].index)
        alt = {y: det[y].loc[common].sum() for y in (y0, y1)}
        ALLOCC_NOTES.append(f"sensitivity, sum_detailed_common ({len(common)} codes): percent change {100*(alt[y1]/alt[y0]-1):.2f}")
        # form chosen AFTER the miss of the frozen row (see log/frozen.txt); printed apart, never the default
        alld = {y: det[y].sum() / 1000.0 for y in (y0, y1)}
        ALLOCC_NOTES.append(f"after the miss: sum of all detailed rows: {alld[y0]:.1f} -> {alld[y1]:.1f} thousand, "
                            f"percent change {100*(alld[y1]/alld[y0]-1):.2f}")
    elif S.ALL_OCC == "sum_detailed_common":
        det = {y: oews[y][is_detailed(oews[y])].emp.dropna() for y in (y0, y1)}
        common = det[y0].index.intersection(det[y1].index)
        tot = {y: det[y].loc[common].sum() / 1000.0 for y in (y0, y1)}
    else:
        sys.exit(f"STOP: unknown ALL_OCC {S.ALL_OCC}")
    allpct = 100 * (tot[y1] / tot[y0] - 1)
    return occ, sub, tot, allpct, (y0, y1)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    os.makedirs(out, exist_ok=True)
    occ, sub, tot, allpct, (y0, y1) = compute(inputs)
    occ.round(3).to_csv(os.path.join(out, "occupations_1999_2009.tsv"), sep="\t", index=False)
    lines = [f"settings: SOC_GROUP_RULE={S.SOC_GROUP_RULE} ALL_OCC={S.ALL_OCC}",
             f"All occupations: {tot[y0]:.1f} -> {tot[y1]:.1f} thousand, percent change {allpct:.2f}"]
    for pnl, r in sub.iterrows():
        lines.append(f"Panel {pnl} subtotal: {r[f'emp{y0}']:.1f} -> {r[f'emp{y1}']:.1f} thousand, percent change {r['pct']:.2f}")
    lines += [f"all occupations: {n}" for n in ALLOCC_NOTES]
    lines += [f"broad-row fallback (BROAD_FALLBACK={S.BROAD_FALLBACK}): {f}" for f in FALLBACKS] or ["broad-row fallback: not used"]
    a = sub.at["A", "pct"]
    lines.append(f"Panel A minus all occupations: {a - allpct:.2f} percentage points")
    with open(os.path.join(out, "result_1999_2009.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
