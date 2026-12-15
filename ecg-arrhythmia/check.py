# usage: python ecg_arrhythmia_check.py path/to/ecg-arrhythmia-1.0.0   (needs numpy, scipy; about 5 GB read)
import sys, os, re, glob, hashlib, collections
import numpy as np
from scipy.io import loadmat
root = sys.argv[1]
SHAOXING_LAST = 10646  # records JS00001..JS10646 are the Shaoxing part, JS10647.. the Ningbo part
AF, AFL, LBBB = "164889003", "164890007", "164909002"

rows = {}  # id -> dict(first line, dx codes, sha256, n invalid samples)
for hea in sorted(glob.glob(f"{root}/WFDBRecords/*/*/*.hea")):
    rid = os.path.basename(hea)[:-4]
    lines = open(hea).read().splitlines()
    dx = next((l.split(":", 1)[1].replace(" ", "").split(",") for l in lines if l.startswith("#Dx")), [])
    mat = hea[:-4] + ".mat"
    sha = hashlib.sha256(open(mat, "rb").read()).hexdigest()
    val = loadmat(mat)["val"]
    # wfdb reads digital value -32768 as NaN in p_signal (invalid sample marker)
    rows[rid] = dict(first=lines[0], dx=dx, sha=sha, nan=int((val == -32768).sum()))

part = lambda r: "Shaoxing" if int(r[2:]) <= SHAOXING_LAST else "Ningbo"
print("records:", len(rows), {p: sum(part(r) == p for r in rows) for p in ("Shaoxing", "Ningbo")})
for p in ("Shaoxing", "Ningbo"):
    c = collections.Counter(code for r, d in rows.items() if part(r) == p for code in set(d["dx"]))
    print(f"{p}: AF {c[AF]}, AFL {c[AFL]}, records with {LBBB} {c[LBBB]}")

groups = collections.defaultdict(list)
for r, d in rows.items(): groups[d["sha"]].append(r)
dups = [sorted(g) for g in groups.values() if len(g) > 1]
print("duplicate groups:", len(dups), "extra copies (records beyond the first of each group):", sum(len(g) - 1 for g in dups))
cross = [g for g in dups if {part(r) for r in g} == {"Shaoxing", "Ningbo"}]
print("groups present in both parts:", len(cross), "; within one part:", len(dups) - len(cross))
for g in cross:
    print(" ", " ".join(f"{r}[{part(r)[0]}:{'AF' if AF in rows[r]['dx'] else ''}{'AFL' if AFL in rows[r]['dx'] else ''}]" for r in g))
print("  of which Shaoxing member AF and Ningbo member AFL:",
      sum(any(part(r) == "Shaoxing" and AF in rows[r]["dx"] for r in g) and any(part(r) == "Ningbo" and AFL in rows[r]["dx"] for r in g) for g in cross))

# a valid record line is "name nsig fs nsamples [basedate basetime]"
bad = [r for r, d in rows.items() if d["first"].split()[0] != r or len(d["first"].split()) not in (4, 6) or not d["first"].split()[3].isdigit()]
print("malformed first header line:", len(bad))
for r in bad: print(" ", r, repr(rows[r]["first"]))
nan = sorted(r for r, d in rows.items() if d["nan"])
print("records with invalid (NaN) samples:", len(nan), "parts:", collections.Counter(part(r) for r in nan))
print(" ", " ".join(nan))
