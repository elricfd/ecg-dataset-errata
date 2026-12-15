# Draft: CODE-test lead order

- **Venue:** GitHub issue on https://github.com/antonior92/automatic-ecg-diagnosis (new issue)
- **Title:** Lead order of ecg_tracings.hdf5: README and Zenodo list aVR, aVL, aVF, the file holds aVL, aVF, aVR
- **Status:** posted 2026-12-15, https://github.com/antonior92/automatic-ecg-diagnosis/issues/38
- **Existing issue check (read-only, 2026-12-15):** `gh issue list -R antonior92/automatic-ecg-diagnosis --search lead --state all` plus searches for `aVR`, `aVL`, `order`, `channel` found no issue on this mismatch. Related, closed: #3 ("Database format", the maintainer's reply there already gives the order `DI, DII, DIII, AVL, AVF, AVR, ...`) and #10 ("Contradicting input description in Readme", about units only). Mention #3 in the body. Re-run the search before posting.

---

Hi, and thank you for releasing CODE-test.

The documented lead order of `ecg_tracings.hdf5` differs between sources.

**Zenodo description** (record 3765780, v1.0.3, https://doi.org/10.5281/zenodo.3765780):

> the third dimension to the 12 different leads of the ECG exams in the following order: `{DI, DII, DIII, AVR, AVL, AVF, V1, V2, V3, V4, V5, V6}`.

**GitHub README** of this repository (master):

> The leads are ordered in the following order: `{DI, DII, DIII, AVR, AVL, AVF, V1, V2, V3, V4, V5, V6}`.

**README.md inside data.zip** (Zenodo download, quoted from a local copy):

> the third dimension to the 12 different leads of the ECG exams in the following order: `{DI, DII, DIII, AVL, AVF, AVR, V1, V2, V3, V4, V5, V6}`.

Issue #3 also gives `{DI, DII, DIII, AVL, AVF, AVR, V1, ...}`.

**Check against the data.** With I and II taken as given, the augmented leads follow from aVR = -(I+II)/2, aVL = I - II/2, aVF = II - I/2. This holds in any lead order, unlike aVR + aVL + aVF = 0, which is symmetric in the three and cannot tell the orders apart. The script below compares file columns 3, 4, 5 with these reference signals for all 6 role assignments (mean absolute error divided by mean absolute reference, averaged over the three leads; a record "fits" an order below 0.5).

Result on the 827 records of `ecg_tracings.hdf5` (output of the script, pasted below):

- order aVR, aVL, aVF (Zenodo, GitHub README): fits 0 of 827 records, median relative error 1.80
- order aVL, aVF, aVR (readme in data.zip): fits 791 of 827 records, median relative error 0.029
- 36 records fit no assignment of the three columns (indices below); this looks like a property of those recordings and is only a side note

So the file appears to follow the readme in data.zip, and the Zenodo description and GitHub README would need the order `DI, DII, DIII, AVL, AVF, AVR, V1..V6`. Anyone feeding the file to a model expecting standard order needs to move columns 3, 4, 5 to 5, 3, 4 (that is `x[..., [0, 1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11]]`). I may have misread something, so a check on your side would be welcome.

Reproduce (any machine with numpy and h5py, unzip `data.zip` from Zenodo first; runs in a few seconds):

```python
# usage: python codetest_lead_check.py path/to/ecg_tracings.hdf5
import sys, itertools, numpy as np, h5py
x = np.asarray(h5py.File(sys.argv[1], "r")["tracings"], dtype=np.float64)  # (827, 4096, 12)
I, II = x[..., 0], x[..., 1]
ref = {"aVR": -(I + II) / 2, "aVL": I - II / 2, "aVF": II - I / 2}  # Goldberger relations from I and II only
cols = {"documented": ["aVR", "aVL", "aVF"], "in_zip_readme": ["aVL", "aVF", "aVR"]}  # role of file columns 3, 4, 5
def err(r, c, role):  # mean abs error relative to mean abs reference, zero padding is identical in both so it cancels
    return np.abs(x[r, :, c] - ref[role][r]).sum() / np.abs(ref[role][r]).sum()
def total(r, roles):
    return np.mean([err(r, c, role) for c, role in zip((3, 4, 5), roles)])
perms = list(itertools.permutations(["aVR", "aVL", "aVF"]))
E = np.array([[total(r, p) for p in perms] for r in range(len(x))])
best = E.argmin(1)
TH = 0.5  # a record "fits" a lead order when mean relative error over the 3 limb leads is below TH
fits = E < TH
ok_doc = fits[:, perms.index(tuple(cols["documented"]))]
ok_zip = fits[:, perms.index(tuple(cols["in_zip_readme"]))]
print("records:", len(x))
print("fit documented order (aVR,aVL,aVF):", ok_doc.sum())
print("fit in-zip readme order (aVL,aVF,aVR):", ok_zip.sum())
for p, f in zip(perms, fits.T): print("fit", p, f.sum())
none = np.flatnonzero(~fits.any(1))
print("fit no permutation:", len(none), none.tolist())
print("median error, documented:", np.median(E[:, perms.index(tuple(cols["documented"]))]).round(3),
      "in-zip:", np.median(E[:, perms.index(tuple(cols["in_zip_readme"]))]).round(3))
print("--- threshold sweep / argmin")
for th in (0.1, 0.2, 0.3, 0.5, 1.0):
    f = E < th; print(th, "in-zip fit", f[:, perms.index(("aVL","aVF","aVR"))].sum(), "none", (~f.any(1)).sum())
import collections
print("argmin:", {p: int((best == i).sum()) for i, p in enumerate(perms)})
print("in-zip is argmin:", int((best == perms.index(("aVL","aVF","aVR"))).sum()), "documented is argmin:", int((best == perms.index(("aVR","aVL","aVF"))).sum()))
```

Output on my copy:

```
records: 827
fit documented order (aVR,aVL,aVF): 0
fit in-zip readme order (aVL,aVF,aVR): 791
fit ('aVR', 'aVL', 'aVF') 0
fit ('aVR', 'aVF', 'aVL') 44
fit ('aVL', 'aVR', 'aVF') 9
fit ('aVL', 'aVF', 'aVR') 791
fit ('aVF', 'aVR', 'aVL') 0
fit ('aVF', 'aVL', 'aVR') 11
fit no permutation: 36 [10, 36, 89, 117, 118, 151, 182, 205, 208, 210, 220, 280, 281, 349, 367, 370, 371, 396, 466, 479, 495, 501, 516, 641, 643, 669, 677, 694, 710, 716, 731, 732, 741, 743, 748, 823]
median error, documented: 1.797 in-zip: 0.029
--- threshold sweep / argmin
0.1 in-zip fit 789 none 38
0.2 in-zip fit 790 none 37
0.3 in-zip fit 791 none 36
0.5 in-zip fit 791 none 36
1.0 in-zip fit 791 none 36
argmin: {('aVR', 'aVL', 'aVF'): 16, ('aVR', 'aVF', 'aVL'): 11, ('aVL', 'aVR', 'aVF'): 4, ('aVL', 'aVF', 'aVR'): 791, ('aVF', 'aVR', 'aVL'): 4, ('aVF', 'aVL', 'aVR'): 1}
in-zip is argmin: 791 documented is argmin: 16
```

Thanks again for the dataset.
