# Notebooks

Colab notebooks for the CRNN+CTC vs TrOCR comparison on handwritten Amharic
(Fidel handwritten and AHL-D 29K). Training, evaluation, ablations, exploratory
analysis and result merging are all here.

## Layout

```
ml/notebooks/
├── common/
│   └── htr_common.py        shared library (splits, vocabulary, preprocessing,
│                            augmentation, training, metrics); identical for every run
├── fidel_s42/               Fidel (handwritten), seed 42
│   └── 00 → 04, 06
├── fidel_s123/              Fidel (handwritten), seed 123
│   └── 00 → 04, 05, 05b, 06
├── ahld_s42/                AHL-D 29K, seed 42
│   └── 00 → 04, 05 (EDA), 06
├── ahld_s123/               AHL-D 29K, seed 123
│   └── 00 → 04, 05, 05b, 06
└── merge/
    └── 07_merge_results.ipynb
```

Each folder is one run configuration (dataset + seed). The configuration name is
also the value of `PERSON` in the first code cell of every notebook and the name
of the Drive folder `AmharicHTR_<config>`.

## Notebook order

| # | Notebook | Purpose |
|---|----------|---------|
| 00 | `00_setup_mount_drive` | Mount Drive, check GPU, datasets and Amharic font |
| 01 | `01_prepare_data` | Download, clean and split the data; print the split fingerprint |
| 02 | `02_train_crnn` | Train CRNN+CTC |
| 03 | `03_train_trocr` | Train TrOCR |
| 04 | `04_evaluate_and_analyze` | Within- and cross-dataset tests, efficiency, error analysis, significance test, dashboard |
| 05 | `05_ablations_lowdata_decoding` | Low-data (CRNN 25%/50%, TrOCR 25%) and greedy vs beam-4 decoding (`fidel_s123`, `ahld_s123`) |
| 05 | `05_dataset_exploration_EDA` | Exploratory analysis of both datasets (`ahld_s42`) |
| 05b | `05b_rerun_trocr25` | Rerun of the TrOCR 25% run with patience 20 and at most 40 epochs (`fidel_s123`, `ahld_s123`) |
| 06 | `06_package_and_submit` | Check required files and build `SUBMIT_<config>.zip` |
| 07 | `merge/07_merge_results` | Merge the four zips into final tables and figures |

## Running a configuration

1. Create `My Drive/AmharicHTR_<config>/code/` and upload that folder's notebooks
   **plus** `common/htr_common.py` into it. The path matters: the notebooks load
   `htr_common.py` from there.
2. Open `00_setup_mount_drive.ipynb` with Google Colaboratory, select a T4 GPU and Run all.
3. Run the remaining notebooks in numeric order. Training notebooks resume from the
   last finished epoch after a disconnect: open the notebook again and Run all.
4. Run `06_package_and_submit.ipynb`; every line must read `OK`.

## Training settings

| | CRNN+CTC | TrOCR |
|---|---|---|
| Max epochs | 50 | 20 |
| Early-stopping patience | 6 | 4 |
| Time budget per run | 3 GPU-hours | 3 GPU-hours |
| Effective batch size | 32 | 32 (16 × 2 accumulation) |

Exception: the TrOCR 25% low-data run (`05b_rerun_trocr25`) uses patience 20 and a
40-epoch cap. With patience 4 it stopped inside TrOCR's initial plateau
(validation CER about 0.9 for the first epochs), so its CER reflected the early
stop and not the amount of training data. Nothing else is rerun; the CRNN 25% and
50% runs, the TrOCR 50% run and the decoding ablation are unchanged.

## Rules that keep results comparable

- `common/htr_common.py` is not edited per run; a change is made once and copied everywhere.
- Seeds and run names are not changed.
- The test set is never used for training or for choosing settings.
- All runs use a T4 GPU so speed numbers are comparable.
