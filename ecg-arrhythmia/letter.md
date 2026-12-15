# Draft: ecg-arrhythmia (PhysioNet) label and file issues

- **Venue:** PhysioNet project page, "Corresponding Author" field: https://physionet.org/content/ecg-arrhythmia/1.0.0/ (project authors Jianwei Zheng, Hangyuan Guo, Huimin Chu). The page shows "You must be logged in to view the contact information", so the author address is only visible with a (free) PhysioNet account. Fallback if there is no reply: contact@physionet.org (the only address on the project and about pages), citing DOI 10.13026/wgex-er52.
- **Title:** ecg-arrhythmia 1.0.0: atrial fibrillation coded as flutter in the Ningbo part, plus four file-level issues
- **Status:** sent 2026-12-15 by email to H. Guo and H. Chu (corresponding addresses from their 2020 papers), cc contact@physionet.org; the email linked here for lists, script and figures
- **Not checked:** the Challenge 2020/2021 copies of this data are not available locally (data/raw/challenge-partial/chapman_shaoxing is empty). The Challenge's own `dx_mapping_scored.csv` (local copy, columns for the Chapman-Shaoxing and Ningbo sets) gives the same AF/AFL/LBBB counts as below: AF 1780 and 0, AFL 445 and 7615, LBBB 205 and 35. The project page says the format "is designed to keep consistency with other databases used for the PhysioNet/Computing in Cardiology Challenge 2021", so the same issues probably carry into Challenge 2021 training data; I did not verify that.

---

Dear Dr. Zheng, Dr. Guo and Dr. Chu,

Thank you for publishing this database. While using it for cross-dataset evaluation I found the points below in ecg-arrhythmia 1.0.0. All counts come from the script at the end, run on the unmodified download (45,152 records). "Shaoxing" means records JS00001 to JS10646 (10,247 present), "Ningbo" means JS10647 onwards (34,905), following the 10,646-patient figshare release described on the project page. Please correct me where I misread the data.

**1. Atrial fibrillation appears to be coded as atrial flutter in the Ningbo part.**
The Ningbo part has 0 records with SNOMED code 164889003 (atrial fibrillation) and 7,615 with 164890007 (atrial flutter). The Shaoxing part has 1,780 and 445. Byte-identical recordings (same SHA-256 of the .mat file) that appear in both parts are coded AF in Shaoxing and AFL in Ningbo. Pairs (Shaoxing id, Ningbo id), 12 of them:

```
JS00321 JS16520
JS01424 JS16720
JS02063 JS16240
JS02894 JS16171
JS03070 JS18466
JS03127 JS15186
JS03831 JS13601
JS05678 JS15897
JS06306 JS17689
JS06370 JS18476
JS07992 JS13501
JS08448 JS17631
```

One more shared recording, JS07755 / JS19963, is coded AFL in both. In `ConditionNames_SNOMED-CT.csv` the acronym `AF` is mapped to "Atrial Flutter" (164890007) and `AFIB` to "Atrial Fibrillation" (164889003). My guess, not verified, is that the Ningbo export used the acronym AF for fibrillation and it was then mapped as flutter. If so, the Ningbo AFL codes would mostly be AF. Could you confirm which is correct?

**2. One SNOMED code for three conditions.**
`ConditionNames_SNOMED-CT.csv` maps three acronyms to 164909002:

```
LBBB,left bundle branch block,164909002
LBBBB,left back bundle branch block,164909002
LFBBB,left front bundle branch block,164909002
```

so left bundle branch block and the left posterior ("back") and left anterior ("front") fascicular blocks cannot be told apart in the headers (205 Shaoxing and 35 Ningbo records carry the code). The project page also names the file `ConditionNames_SNOMED-CT.xlsx`; the download contains a `.csv`.

**3. 87 byte-identical duplicate recordings.**
87 .mat files are exact copies of another .mat file (87 groups of two): 71 pairs span Shaoxing and Ningbo, 16 lie within one part. Find them with the SHA-256 of the .mat files (script below). This matters for train/test splits, since the copies sit under different ids and may land on different sides.

**4. Two malformed header lines.**
In JS01052.hea and JS23074.hea the record line and the first signal line are merged (the newline is missing), and JS23074 has lost its first character. First lines, as stored:

```
JS01052 12 500 500000/mV 16 0 15 31255 0 I
S23074 12 500 5000 JS23074.mat 16+24 1000/mV 16 0 54 12431 0 I
```

Expected, as in all other headers: `JS01052 12 500 5000` then `JS01052.mat 16+24 1000/mV 16 0 15 31255 0 I` on the next line. `wfdb.rdrecord` (python wfdb, version in the repo venv) raises `IndexError: list index out of range` on both records, so my loader skips them.

**5. 97 records contain invalid samples.**
97 .mat files contain the value -32768, which WFDB reads as an invalid sample (NaN in `p_signal`). All 97 are in the Ningbo part:

```
JS10765 JS10767 JS10890 JS10951 JS11887 JS11897 JS11956 JS12751 JS13181 JS14161 JS14343 JS14627 JS14659 JS15624 JS16169 JS16222 JS16813 JS19309 JS19708 JS20330 JS20656 JS21144 JS21617 JS21668 JS21701 JS21853 JS21881 JS23116 JS23450 JS23482 JS23588 JS23786 JS23950 JS24016 JS25106 JS25322 JS25458 JS26009 JS26130 JS26145 JS26245 JS26605 JS26793 JS26843 JS26977 JS27034 JS27170 JS27271 JS27278 JS27407 JS27460 JS27835 JS27985 JS28075 JS28648 JS28757 JS33280 JS34479 JS34509 JS34788 JS34868 JS34879 JS35050 JS35065 JS35192 JS35654 JS35727 JS36015 JS36018 JS36189 JS36244 JS36568 JS36731 JS37105 JS37173 JS37176 JS37439 JS37592 JS37609 JS37781 JS38231 JS38252 JS41844 JS41908 JS41935 JS42026 JS42330 JS42400 JS42415 JS42614 JS42631 JS42676 JS43330 JS43400 JS43569 JS43710 JS44571
```

Reproduction (python with numpy and scipy; run as `python check.py path/to/ecg-arrhythmia-1.0.0`; about 20 seconds on an SSD):

```python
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
```

Output on my copy (cross-part pair list shortened, the full list prints at the end of "groups present in both parts"):

```
records: 45152 {'Shaoxing': 10247, 'Ningbo': 34905}
Shaoxing: AF 1780, AFL 445, records with 164909002 205
Ningbo: AF 0, AFL 7615, records with 164909002 35
duplicate groups: 87 extra copies (records beyond the first of each group): 87
groups present in both parts: 71 ; within one part: 16
  of which Shaoxing member AF and Ningbo member AFL: 12
malformed first header line: 2
records with invalid (NaN) samples: 97 parts: Counter({'Ningbo': 97})
```

Thank you for your time. Corrections to the labels or files, or a note in the release notes, would help everyone using the data.
