# usage: python figures.py path/to/ecg-arrhythmia-1.0.0 outdir   (numpy, scipy, matplotlib)
import sys, glob, os, collections
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.io import loadmat

root, out = sys.argv[1], sys.argv[2]
AF, AFL, SHAOXING_LAST = "164889003", "164890007", 10646
plt.rcParams.update({"font.family": "Helvetica", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

# fig 1: af / afl record counts per part
c = {p: collections.Counter() for p in ("Shaoxing", "Ningbo")}
for hea in glob.glob(f"{root}/WFDBRecords/*/*/*.hea"):
    rid = os.path.basename(hea)[:-4]
    dx = next((l.split(":", 1)[1].strip().replace(" ", "").split(",") for l in open(hea) if l.startswith("#Dx")), [])
    c["Shaoxing" if int(rid[2:]) <= SHAOXING_LAST else "Ningbo"].update(set(dx) & {AF, AFL})
fig, ax = plt.subplots(figsize=(5.2, 2.2))
rows = [("Shaoxing", AF), ("Shaoxing", AFL), ("Ningbo", AF), ("Ningbo", AFL)]
y = [3.2, 2.4, 1, 0.2]
for yi, (p, code) in zip(y, rows):
    n = c[p][code]
    ax.barh(yi, n, height=0.6, color="black" if code == AF else "0.65")
    ax.text(n + 80, yi, f"{n:,}", va="center")
ax.set_yticks(y, [f"{p}  {'AF 164889003' if k == AF else 'AFL 164890007'}" for p, k in rows])
ax.set_xlabel("records carrying the code")
ax.set_xlim(0, 8800)
ax.set_title("Atrial fibrillation and flutter codes by part, ecg-arrhythmia 1.0.0", loc="left", fontsize=9)
fig.tight_layout(); fig.savefig(f"{out}/af_afl_counts.png", dpi=200)

# fig 2: one byte-identical pair, lead II, coded differently
fig, axes = plt.subplots(2, 1, figsize=(5.2, 3.2), sharex=True, sharey=True)
for ax, (rid, part, lab) in zip(axes, [("JS00321", "Shaoxing", "AF (164889003)"), ("JS16520", "Ningbo", "AFL (164890007)")]):
    mat = glob.glob(f"{root}/WFDBRecords/*/*/{rid}.mat")[0]
    sig = loadmat(mat)["val"][1, :2500] / 1000  # lead II, first 5 s, 1000 adu/mV
    ax.plot(np.arange(2500) / 500, sig, color="black", lw=0.8)
    ax.set_title(f"{rid} ({part}): {lab}", loc="left", fontsize=9)
    ax.set_ylabel("mV")
axes[1].set_xlabel("s, lead II")
fig.suptitle("Same .mat file (identical SHA-256), two diagnoses", x=0.02, ha="left", fontsize=9)
fig.tight_layout(); fig.savefig(f"{out}/identical_pair_JS00321_JS16520.png", dpi=200)
