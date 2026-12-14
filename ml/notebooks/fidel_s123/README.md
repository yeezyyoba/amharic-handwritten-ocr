# fidel_s123

- Dataset: Fidel (handwritten)
- Seed: 123
- Scope: Main runs on Fidel, plus the low-data and decoding ablations and the TrOCR 25% rerun.
- Drive folder: `My Drive/AmharicHTR_fidel_s123/code/` (upload these notebooks plus `../common/htr_common.py`)

## Run order

1. `00_setup_mount_drive.ipynb`: Mount Drive, check GPU, datasets and font
2. `01_prepare_data.ipynb`: Download, clean and split the data
3. `02_train_crnn.ipynb`: Train CRNN+CTC
4. `03_train_trocr.ipynb`: Train TrOCR
5. `04_evaluate_and_analyze.ipynb`: Evaluate, cross-dataset test, efficiency, error analysis
6. `05_ablations_lowdata_decoding.ipynb`: Low-data and decoding ablations
7. `05b_rerun_trocr25.ipynb`: Rerun TrOCR 25% (patience 20, max 40 epochs)
8. `06_package_and_submit.ipynb`: Check files and build the submission zip

Training notebooks resume after a disconnect: open the notebook again and Run all.
