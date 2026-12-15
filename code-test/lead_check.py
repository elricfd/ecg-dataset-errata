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
