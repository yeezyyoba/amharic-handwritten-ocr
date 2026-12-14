# fidel_s42

- Dataset: Fidel (handwritten)
- Seed: 42
- Scope: Main CRNN+CTC and TrOCR runs on Fidel.
- Drive folder: `My Drive/AmharicHTR_fidel_s42/code/` (upload these notebooks plus `../common/htr_common.py`)

## Run order

1. `00_setup_mount_drive.ipynb`: Mount Drive, check GPU, datasets and font
2. `01_prepare_data.ipynb`: Download, clean and split the data
3. `02_train_crnn.ipynb`: Train CRNN+CTC
4. `03_train_trocr.ipynb`: Train TrOCR
5. `04_evaluate_and_analyze.ipynb`: Evaluate, cross-dataset test, efficiency, error analysis
6. `06_package_and_submit.ipynb`: Check files and build the submission zip

Training notebooks resume after a disconnect: open the notebook again and Run all.
