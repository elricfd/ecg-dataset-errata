# ECG dataset errata

These checks use the original downloads from [CODE-test](https://doi.org/10.5281/zenodo.3765780) and [PhysioNet ecg-arrhythmia 1.0.0](https://physionet.org/content/ecg-arrhythmia/1.0.0/). I found the discrepancies while [comparing ECG models across datasets](https://github.com/elricfd/ecg-fm-crossval).

## CODE-test lead order

In `ecg_tracings.hdf5`, the first six leads are I, II, III, aVL, aVF, aVR. The README inside `data.zip` gives this order. The Zenodo description and the project README listed aVR, aVL, aVF for the last three.

[The script](code-test/lead_check.py) calculates the augmented leads from I and II and checks all six permutations. Of 827 recordings, 791 fit the order in the archive and none fit the order on Zenodo. The remaining 36 fit no permutation at a mean relative error below 0.5.

For a model expecting I, II, III, aVR, aVL, aVF, V1 through V6, reorder the last axis of the original array once.

```python
x = x[..., [0, 1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11]]
```

[Issue #38](https://github.com/antonior92/automatic-ecg-diagnosis/issues/38) includes the [error thresholds and record indices](code-test/issue.md).

## Chapman-Shaoxing and Ningbo

Of the 71 waveform pairs shared by the two sites, 12 carry an atrial fibrillation (AF) code in Shaoxing and an atrial flutter (AFL) code in Ningbo. The discrepancy leaves the intended diagnosis uncertain.

| Site | Records | AF (164889003) | AFL (164890007) |
|---|---:|---:|---:|
| Shaoxing | 10,247 | 1,780 | 445 |
| Ningbo | 34,905 | 0 | 7,615 |

![Identical waveforms with different labels for JS00321 and JS16520](ecg-arrhythmia/identical_pair_JS00321_JS16520.png)

Another 16 duplicate pairs occur within a site. A split by record ID alone can put the same waveform in training and testing.

The code table assigns 164909002 to left bundle branch block and both left fascicular blocks. Two headers are malformed, and 97 Ningbo recordings contain invalid samples. The [report sent to the authors](ecg-arrhythmia/letter.md) lists the affected records and the [AF and AFL counts](ecg-arrhythmia/af_afl_counts.png) by site.

## Reproduce the counts

In a virtual environment at the repository root on macOS or Linux, use the extracted HDF5 file and the directory containing `WFDBRecords/`. Only the figure script needs Matplotlib.

```sh
python3 -m pip install numpy h5py scipy matplotlib
python3 code-test/lead_check.py path/to/ecg_tracings.hdf5
python3 ecg-arrhythmia/check.py path/to/ecg-arrhythmia-1.0.0
python3 ecg-arrhythmia/figures.py path/to/ecg-arrhythmia-1.0.0 ecg-arrhythmia
```
