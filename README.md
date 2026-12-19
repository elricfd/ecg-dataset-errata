# ECG dataset errata

## CODE-test

In [CODE-test](https://doi.org/10.5281/zenodo.3765780), the augmented leads run aVL, aVF, aVR. That order fits 791 of 827 recordings. The order listed on Zenodo fits none. [Issue #38](https://github.com/antonior92/automatic-ecg-diagnosis/issues/38) gives the check and [record indices](code-test/issue.md).

For models expecting aVR, aVL, aVF, reorder the original array once.

```python
x = x[..., [0, 1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11]]
```

## Chapman-Shaoxing and Ningbo

[PhysioNet’s ecg-arrhythmia release](https://physionet.org/content/ecg-arrhythmia/1.0.0/) contains 71 identical waveform pairs across sites. In 12 pairs, Shaoxing labels the recording as atrial fibrillation and Ningbo labels it as flutter. The [report to the authors](ecg-arrhythmia/letter.md) lists the pairs and other file errors.

[Example pair](ecg-arrhythmia/identical_pair_JS00321_JS16520.png) · [Counts by site](ecg-arrhythmia/af_afl_counts.png)

## Run the checks

Use the extracted HDF5 file and the directory containing `WFDBRecords/`.

```sh
python3 -m pip install numpy h5py scipy matplotlib
python3 code-test/lead_check.py path/to/ecg_tracings.hdf5
python3 ecg-arrhythmia/check.py path/to/ecg-arrhythmia-1.0.0
python3 ecg-arrhythmia/figures.py path/to/ecg-arrhythmia-1.0.0 ecg-arrhythmia
```
