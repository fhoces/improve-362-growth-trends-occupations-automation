"""Tests on made-up files, with planted errors that must fail.

Usage: python3 test/test_all.py <real inputs folder> <output folder>
Writes <output folder>/checks.txt. Exit code 1 if any check fails.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

import lxml.html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import independent  # noqa: E402

real, outdir = sys.argv[1], sys.argv[2]
os.makedirs(outdir, exist_ok=True)
py = sys.executable
work = tempfile.mkdtemp(prefix="t362-")
fake = os.path.join(work, "fake")
subprocess.run([py, "-I", os.path.join(HERE, "make_fake.py"), real, fake], check=True, capture_output=True)
truth = json.load(open(os.path.join(fake, "truth.json")))
lines, ok = [], True


def check(name, a, b, passed):
    global ok
    ok &= passed
    lines.append(f"{'PASS' if passed else 'FAIL'}\t{name}\t{a}\t{b}")


def run(codedir, inputs):
    r = subprocess.run([py, "-I", os.path.join(codedir, "run_all.py"), inputs, os.path.join(work, "o")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        return None
    res = {}
    for ln in open(os.path.join(work, "o", "result_1999_2009.txt")):
        if ln.startswith("Panel A subtotal") or ln.startswith("Panel B subtotal") or ln.startswith("All occupations"):
            res[ln.split(":")[0]] = float(ln.rsplit(" ", 1)[1])
    return res


x1018 = os.path.join(real, "crosswalk/soc_2010_to_2018_crosswalk.xlsx")
x0010 = os.path.join(real, "crosswalk/onet_2009_to_2010_crosswalk.csv")
art = os.path.join(real, "article/mlr-2022-handel.html")
grp = independent.groups(art, x1018, x0010, merge=True)
exp = independent.panel_pct(truth, grp)
# the made-up total row is the sum of all made-up detailed occupations
exp_all = 100 * (sum(truth["2009"].values()) / sum(truth["1999"].values()) - 1)

# 1. our code against the independent version on made-up files
got = run(os.path.join(ROOT, "code"), fake)
check("run on made-up files", "ran" if got else "stopped", "ran", got is not None)
if got:
    for p in ("A", "B"):
        g = got[f"Panel {p} subtotal"]
        check(f"panel {p} percent change, ours vs independent", round(g, 2), round(exp[p], 2), abs(g - exp[p]) < 0.006)
    g = got["All occupations"]
    check("all occupations, ours vs independent", round(g, 2), round(exp_all, 2), abs(g - exp_all) < 0.006)

# 2. the last step on the printed levels of Table 2 (read from the page) gives Table 3
doc = lxml.html.parse(art).getroot()
def table(caption):
    return [t for t in doc.iter("table") if caption in t.text_content()][0]
def rows(t):
    for tr in t.iter("tr"):
        cells = [c.text_content().strip() for c in tr if c.tag in ("td", "th")]
        if cells:
            yield cells
num = lambda s: float(s.replace(",", ""))  # noqa: E731
t2 = list(rows(table("Table 2. Job trends for detailed occupations")))
t3 = list(rows(table("Table 3. Job trends for detailed occupations")))
sub2 = [r for r in t2 if len(r) > 6 and r[1] == "Subtotal"][0]
sub3 = [r for r in t3 if len(r) > 6 and r[1].startswith("Subtotal")][0]
all2 = [r for r in t2 if len(r) > 6 and r[0] == "00-0000"][0]
all3 = [r for r in t3 if len(r) > 6 and r[0] == "00-0000"][0]
pa = 100 * (num(sub2[3]) / num(sub2[2]) - 1)
pall = 100 * (num(all2[3]) / num(all2[2]) - 1)
check("step on printed levels, panel A 1999-2009", f"{pa:.1f}", sub3[6], f"{pa:.1f}" == sub3[6])
check("step on printed levels, all occupations 1999-2009", f"{pall:.1f}", all3[6], f"{pall:.1f}" == all3[6])

# 3. planted errors: each must make check 1 fail (or stop the run)
plants = {
    "wrong filter: printed code only (no SOC 2018 merge)":
        ("settings.py", 'SOC_GROUP_RULE = "soc2018_group"', 'SOC_GROUP_RULE = "printed_code_only"'),
    "wrong aggregation: mean of occupation growth rates":
        ("run_all.py", 'sub["pct"] = 100 * (sub[f"emp{y1}"] / sub[f"emp{y0}"] - 1)',
         'sub["pct"] = occ.groupby("panel")["pct"].mean()'),
    "wrong merge key: SOC 2010 codes looked up directly in SOC 2000 files":
        ("run_all.py", "c00 = soc2000_codes(c10, x0010)", "c00 = c10"),
    "years swapped":
        ("run_all.py", "y0, y1 = sorted(oews)", "y1, y0 = sorted(oews)"),
    "broad-row fallback switched off (1999 27-3020)":
        ("settings.py", "BROAD_FALLBACK = True", "BROAD_FALLBACK = False"),
    "all occupations in 1999 from the detailed rows instead of the major rows":
        ("run_all.py", "tot[y] = major_sum(d) / 1000.0", "tot[y] = d[is_detailed(d)].emp.sum() / 1000.0"),
    "2009 file read for both years":
        ("settings.py", '1999: "oews/oes99nat.zip"', '1999: "oews/oesm09nat.zip"'),
}
for name, (f, old, new) in plants.items():
    cdir = os.path.join(work, "plant")
    shutil.rmtree(cdir, ignore_errors=True)
    shutil.copytree(os.path.join(ROOT, "code"), cdir, ignore=shutil.ignore_patterns("__pycache__"))
    src = open(os.path.join(cdir, f)).read()
    if old not in src:
        check(f"planted error applied: {name}", "not applied", "applied", False)
        continue
    open(os.path.join(cdir, f), "w").write(src.replace(old, new))
    g = run(cdir, fake)
    caught = g is None or any(abs(g[f"Panel {p} subtotal"] - exp[p]) > 0.006 for p in ("A", "B")) \
        or abs(g["All occupations"] - exp_all) > 0.006
    shown = "stopped" if g is None else f"A {g['Panel A subtotal']:.2f}, B {g['Panel B subtotal']:.2f}, all {g['All occupations']:.2f}"
    check(f"planted error caught: {name}", shown, f"A {exp['A']:.2f}, B {exp['B']:.2f}, all {exp_all:.2f}", caught)

open(os.path.join(outdir, "checks.txt"), "w").write(
    "result\tcheck\tours\ttarget\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
shutil.rmtree(work)
sys.exit(0 if ok else 1)
