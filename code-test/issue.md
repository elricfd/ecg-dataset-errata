# Lead order in CODE-test

[Issue #38](https://github.com/antonior92/automatic-ecg-diagnosis/issues/38) reported the discrepancy on 15 December 2026. The [Zenodo description](https://doi.org/10.5281/zenodo.3765780) (v1.0.3) and the GitHub README on master listed aVR, aVL, aVF. The README in `data.zip` and [issue #3](https://github.com/antonior92/automatic-ecg-diagnosis/issues/3) listed aVL, aVF, aVR.

The sum of the three augmented leads is zero in any order. To distinguish the six permutations, the [check](lead_check.py) predicts each signal from leads I and II.

| Lead | Expected signal |
|---|---|
| aVR | −(I + II)/2 |
| aVL | I − II/2 |
| aVF | II − I/2 |

For each recording, the script divides the mean absolute error by the mean absolute predicted amplitude for each lead, then averages the three ratios. A permutation fits if its error is below 0.5. More than one permutation can fit.

The archive order had the lowest error in 791 of 827 recordings. Its median error was 0.029, compared with 1.797 for the order on Zenodo. None of the six permutations fit the remaining 36 recordings. Their zero-based indices appear below.

For standard lead order, use `x[..., [0, 1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11]]` on the original tracings.

## Reproduce the check

Extract `data.zip` and run the script from the repository root with NumPy and h5py installed.

```sh
python code-test/lead_check.py path/to/ecg_tracings.hdf5
```

## Results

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
