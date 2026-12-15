# ecg-dataset-errata

Problems found in public ECG datasets while running [ecg-fm-crossval](https://github.com/elricfd/ecg-fm-crossval), each with a script that reproduces the counts from the unmodified download.

| Dataset | Finding | Script | Report |
|---|---|---|---|
| CODE-test (Ribeiro 2020, Zenodo 3765780) | `ecg_tracings.hdf5` stores leads as I, II, III, aVL, aVF, aVR; the Zenodo page and GitHub README say aVR, aVL, aVF. 791 of 827 records fit the stored order, 0 fit the documented one, 36 fit none | `code-test/lead_check.py` | `code-test/issue.md`, posted as [antonior92/automatic-ecg-diagnosis#38](https://github.com/antonior92/automatic-ecg-diagnosis/issues/38) |
| PhysioNet ecg-arrhythmia 1.0.0 (Chapman-Shaoxing/Ningbo) | Ningbo has 0 AF and 7615 AFL codes, 12 byte-identical recordings are AF in Shaoxing and AFL in Ningbo; one SNOMED code for LBBB and both fascicular blocks; 87 duplicate recordings; 2 malformed headers; 97 Ningbo records with invalid samples | `ecg-arrhythmia/check.py` | `ecg-arrhythmia/letter.md`, sent to the dataset authors 2026-12-15; figures `af_afl_counts.png`, `identical_pair_JS00321_JS16520.png` (`figures.py`) |

Run: `python code-test/lead_check.py path/to/ecg_tracings.hdf5` (numpy, h5py), `python ecg-arrhythmia/check.py path/to/ecg-arrhythmia-1.0.0` (numpy, scipy).
