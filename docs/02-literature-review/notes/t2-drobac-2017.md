# OCR and Post-Correction of Historical Finnish Texts (Drobac et al., 2017)
**Theme:** T2
**Read by:** Leawi **Date read:** 2026-11-29
**Citation (IEEE):** S. Drobac, P. Kauppinen, and K. Lindén, "OCR and post-correction of historical Finnish texts," in *Proc. 21st Nordic Conf. Computational Linguistics (NoDaLiDa)*, Gothenburg, Sweden, 2017, pp. 70–76.
**Link / DOI:** Not listed in the paper

## Problem
Digitizing historical Finnish newspapers and magazines is challenging due to Gothic/Fraktur fonts, non-standardized 19th-century orthography, poor physical page quality, and the lack of comprehensive historical lexicons. The authors investigate whether training the open-source Ocropy LSTM framework on historical Finnish data can outperform ABBYY FineReader, and whether a lightweight, lexicon-backed post-correction model can further improve recognition accuracy.

## Method
* **OCR Pipeline (Ocropy):** Line images are binarized and vertically normalized (`ocropus-nlib`), then used to train LSTM recognition models (`ocropus-rtrain`) until development-set accuracy plateaus. 
* **Post-Correction (Unstructured Classifier & Lexicon):** Adopts the lightweight method of Silfverberg et al. (2016) without a language model or segmentation model:
  * *Error model:* Weighted context-sensitive parallel replace rules implemented as a Weighted Finite-State Transducer (WFST), learned by running the OCR models on their own training sets and iteratively aligning predictions with ground truth at the character level.
  * *Frequency threshold ($T$):* Rules are filtered by a minimum occurrence threshold $T$ tuned on the development set (high thresholds such as $T = 60\text{–}70$ for NATLIB prevented corrupting already-correct words). The final error model is retrained on combined train + dev data.
  * *Lexicon:* A modern Finnish finite-state morphology modified to accept 19th-century spellings and leading/trailing punctuation (retaining punctuation as context cues for substitutions).
  * *Application:* Test lines are split at spaces, corrected token-by-token independently, and rejoined.

## Data
Line-level images paired with manually transcribed ground truth from the National Library of Finland's historical newspaper and magazine corpus (printed Fraktur Finnish):
* **DIGI (~12,000+ lines):** Randomly sampled across the entire corpus (~12,000 non-punctuational tokens retrieved with their lines, cropped via ABBYY FineReader; unreadable lines excluded). Split: 9,345 train / 1,038 dev / 2,046 test (78,116 test characters).
* **NATLIB (54,087 lines):** Segmented from 225 consecutive pages of historical documents. Split: 43,704 train / 100 dev / 5,308 test (small dev set kept to speed up checkpoint evaluation).

## Evaluation
* **Metric:** Character Accuracy Rate ($\text{CAR} = 100\% \times \frac{\text{correct}}{\text{correct} + \text{errors}}$), where $\text{errors}$ is the character-level Levenshtein distance (including insertions and deletions). CAR is chosen over WER because Finnish has long words where legibility improves substantially without necessarily lowering WER.
* **Error Analysis:** Character confusion analysis performed on the DIGI test set using `ocropus-econf` prior to post-correction.

## Key results
**1. Individual Model Results (CAR):**

| Test Set / Stage | DIGI Model | NATLIB Model |
| :--- | :---: | :---: |
| DIGI-test (OCR only) | 93.50% | 89.05% |
| DIGI-test + Post-corr (DIGI) | **93.68%** | 89.12% |
| DIGI-test + Post-corr (NATLIB) | 93.59% | 89.13% |
| NATLIB-test (OCR only) | 93.82% | 93.59% |
| NATLIB-test + Post-corr (DIGI) | 94.05% | 93.81% |
| NATLIB-test + Post-corr (NATLIB) | **94.13%** | 93.94% |

**2. Combined Model Results (CAR):**

| Test Set / Stage | (1) Scratch | (2) DIGI $\rightarrow$ NATLIB | (3) NATLIB $\rightarrow$ DIGI |
| :--- | :---: | :---: | :---: |
| DIGI-test (OCR) | 93.00% | 91.88% | 92.32% |
| DIGI-test + Post-corr | **93.27%** | 92.00% | 92.57% |
| NATLIB-test (OCR) | 94.83% | 94.25% | 93.68% |
| NATLIB-test + Post-corr | **95.21%** | 94.56% | 94.01% |

* **Key Takeaways:**
  * A small, diverse training set (~10k lines, DIGI) outperformed commercial ABBYY FineReader (90.16%) and generalized better than a $5\times$ larger dataset from consecutive pages (NATLIB), achieving 37% perfect lines on DIGI-test vs. 17% for NATLIB.
  * Combining both datasets (~60k lines) with post-correction reached **95.21% CAR** on NATLIB-test.
  * Top raw OCR errors on DIGI-test were extra space insertions (122 times for DIGI) and hyphen deletions (663 times for NATLIB), alongside severe failures from bad line segmentation (bleeding initial letters) and unseen rare fonts.

## Strengths
* **Data diversity over volume:** Demonstrates that a smaller, randomly sampled training set generalizes better than a much larger consecutive-page set.
* **Lightweight and conservative post-correction:** Fast WFST replace rules with high frequency thresholds ($T$) fix systematic character errors without damaging already-correct words, and retaining leading/trailing punctuation preserves useful substitution context.
* **Actionable error analysis:** Diagnoses specific failure modes (space insertions, hyphen deletions, line segmentation, rare fonts) rather than reporting only aggregate accuracy.

## Weaknesses
* **Cannot fix word-boundary errors:** Because post-correction splits lines at spaces and processes tokens independently, it cannot fix inserted or deleted spaces—even though extra spaces were the DIGI model's most frequent error.
* **Modest post-correction gains:** The unstructured classifier yields small absolute improvements (~0.1%–0.4% CAR).
* **Upstream and resource dependencies:** Highly sensitive to line-segmentation errors and rare fonts, and relies on manually transcribed line-level ground truth and an existing Finnish finite-state morphological lexicon.

## Relevance to our project
* **Training data diversity:** Sampling diverse Amharic writers, handwriting styles, and capture conditions is likely more valuable for generalization than collecting many consecutive pages from a few writers.
* **Conservative, high-threshold rules:** Filtering character-substitution rules by a high frequency threshold ($T$) is a practical lightweight baseline to test for systematic Fidel character confusions while protecting already-correct words from overcorrection.
* **Metric and error auditing:** Reporting CAR/CER alongside WER suits Amharic's long, morphologically rich words, and running an early character confusion matrix and line-segmentation audit will help pinpoint systematic Fidel errors before building heavier neural post-correctors.
* **Scope caveat:** Because this study targets printed historical Finnish (Fraktur) with pre-segmented lines and a 19th-century Finnish FST lexicon, the exact tools will not transfer directly to handwritten Amharic.