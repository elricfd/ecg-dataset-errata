# Labels and recording errors in ecg-arrhythmia 1.0.0

I reported these findings to H. Guo and H. Chu on 15 December 2026 and copied PhysioNet. The [download](https://physionet.org/content/ecg-arrhythmia/1.0.0/) contains 45,152 records. Following the 10,646-patient figshare release, the check assigns JS00001 through JS10646 to Shaoxing (10,247 present) and IDs from JS10647 onwards to Ningbo (34,905).

The Challenge 2021 mapping file gives the same AF, AFL and LBBB counts. I did not check recordings from the Challenge releases.

## Discordant diagnoses

Shaoxing has 1,780 records coded as atrial fibrillation (AF, 164889003) and 445 as atrial flutter (AFL, 164890007). Ningbo has no AF codes and 7,615 AFL codes. The [counts by site](af_afl_counts.png) include twelve pairs with identical waveform files but different diagnoses. Each line gives the Shaoxing ID (AF) followed by the Ningbo ID (AFL).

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

JS07755 and JS19963 share a waveform and both carry AFL. The mapping file assigns `AF` to flutter and `AFIB` to fibrillation. If the Ningbo export used `AF` for fibrillation, the conversion could explain the discrepancy. The recordings alone cannot establish how the export handled these abbreviations. See [JS00321 and JS16520](identical_pair_JS00321_JS16520.png).

## Three diagnoses share a code

`ConditionNames_SNOMED-CT.csv` maps three acronyms to 164909002:

```
LBBB,left bundle branch block,164909002
LBBBB,left back bundle branch block,164909002
LFBBB,left front bundle branch block,164909002
```

The headers cannot distinguish left bundle branch block from left posterior or left anterior fascicular block. The code occurs in 205 Shaoxing and 35 Ningbo records. The project page names an Excel file, but the download supplies CSV.

## Duplicate waveforms

SHA-256 hashes of the `.mat` files identified 87 identical pairs. Of these, 71 span the two sites and 16 occur within a site. Splitting by record ID can put the same signal in both training and test sets.

## Malformed headers

In JS01052.hea and JS23074.hea the record line and the first signal line are merged (the newline is missing), and JS23074 has lost its first character. First lines, as stored:

```
JS01052 12 500 500000/mV 16 0 15 31255 0 I
S23074 12 500 5000 JS23074.mat 16+24 1000/mV 16 0 54 12431 0 I
```

JS01052 should start with `JS01052 12 500 5000` followed on a separate line by `JS01052.mat 16+24 1000/mV 16 0 15 31255 0 I`. Python’s `wfdb.rdrecord` raised `IndexError: list index out of range` on both records. The loader skips them.

## Invalid samples

97 .mat files contain the value -32768, which WFDB reads as an invalid sample (NaN in `p_signal`). All 97 are in the Ningbo part:

```
JS10765 JS10767 JS10890 JS10951 JS11887 JS11897 JS11956 JS12751 JS13181 JS14161 JS14343 JS14627 JS14659 JS15624 JS16169 JS16222 JS16813 JS19309 JS19708 JS20330 JS20656 JS21144 JS21617 JS21668 JS21701 JS21853 JS21881 JS23116 JS23450 JS23482 JS23588 JS23786 JS23950 JS24016 JS25106 JS25322 JS25458 JS26009 JS26130 JS26145 JS26245 JS26605 JS26793 JS26843 JS26977 JS27034 JS27170 JS27271 JS27278 JS27407 JS27460 JS27835 JS27985 JS28075 JS28648 JS28757 JS33280 JS34479 JS34509 JS34788 JS34868 JS34879 JS35050 JS35065 JS35192 JS35654 JS35727 JS36015 JS36018 JS36189 JS36244 JS36568 JS36731 JS37105 JS37173 JS37176 JS37439 JS37592 JS37609 JS37781 JS38231 JS38252 JS41844 JS41908 JS41935 JS42026 JS42330 JS42400 JS42415 JS42614 JS42631 JS42676 JS43330 JS43400 JS43569 JS43710 JS44571
```

## Reproduce the counts

Run [check.py](check.py) from the repository root with NumPy and SciPy installed. It reads about 5 GB and prints all cross-site pairs. The excerpt below omits the individual IDs.

```sh
python ecg-arrhythmia/check.py path/to/ecg-arrhythmia-1.0.0
```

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
