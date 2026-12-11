# Portable Spelling Corrector for a Less-Resourced Language: Amharic (Gezmu et al., 2018)

**Theme:** T2
**Citation (IEEE):** A. M. Gezmu, A. Nürnberger, and B. E. Seyoum, “Portable spelling corrector for a less-resourced language: Amharic,” in *Proc. 11th Int. Conf. Language Resources and Evaluation (LREC 2018)*, Miyazaki, Japan, May 2018, pp. 4127–4132. European Language Resources Association (ELRA).
**Link / DOI:** No DOI listed

## Problem
Amharic is a morphologically rich Semitic language written in a syllabic script (Fidel), making it impractical to build and maintain exhaustive rule-based lexicons or language-dependent spelling rules. Focusing primarily on non-word spelling errors, the authors aim to build a portable, corpus-driven spelling detection and correction system that avoids handcrafted morphological rules and generalizes across languages.

## Method
The system uses a data-driven noisy-channel model to recover the intended word $w_n$ from a candidate set $C$ given preceding context $w_1 \dots w_{n-1}$ and an observed misspelled string $x$:

$$\arg\max_{w_n \in C} \underbrace{P(w_1 w_2 \dots w_{n-1} w_n)}_{\text{Language Model (Prior)}} \cdot \underbrace{P(x \mid w_n)}_{\text{Error Model (Likelihood)}}$$

* **Language Model (Prior):** A word-based trigram model trained on cleaned text corpora.
* **Error Model (Likelihood):** A typing/keyboard-oriented error model adapted from Peter Norvig's substring-based English error model (trained on 40,000 English typing errors), exploiting the fact that Amharic IMEs map directly to QWERTY keystrokes rather than modeling visual character confusions.
* **Text Normalization & Transliteration:**
  * *Homophone folding:* Collapses phonetically identical Fidel characters into canonical forms (e.g., ሐ and ኀ $\rightarrow$ ሀ).
  * *Labiovelar normalization:* Standardizes irregular labiovelars into phonetic counterparts.
  * *Modified SERA transliteration:* Maps Fidel to Latin characters, adjusting standard SERA (which uses uppercase letters and apostrophes such as `bWa` or `'u`) to match actual QWERTY Amharic IME typing patterns.
  * *Structural tokenization:* Replaces numbers with `#` (e.g., በ1990 ዓ.ም. $\rightarrow$ `be # a m`), splits hyphenated compounds (ሥነ-ሥርዓት $\rightarrow$ `sne sr'at`), segments sentences on `::`, `?`, or `:`, and splits tokens on whitespace or `:`.
* **Detection, Candidate Generation & Fallback:**
  * Flags non-word errors by checking tokens against a corpus-derived frequent-term list (frequency cutoff $\ge 8$ in CACO, $\ge 7$ in HaBiT).
  * Generates plausible candidates within a Damerau-Levenshtein edit distance $\le 2$.
  * *Run-on word fallback:* If zero candidates are found, assumes missing spaces and segments the string into sequences of valid words, ranked solely by the trigram language model.
  * Converts the highest-scoring candidate back into Amharic script.

## Data
Because hapax legomena (words occurring only once in a corpus) were overwhelmingly typos, the authors deleted every sentence containing a single-occurrence word during cleaning.

**Training Corpora:**

| Corpus | Source Type | Raw Sentences / Tokens | Cleaned Sentences / Unigrams | Trigrams |
| :--- | :--- | :--- | :--- | :--- |
| CACO (Amharic) | Curated & proofread (3 newspapers, 2 magazines, 14 novels, history/politics/children's books, ELRA, ENA, Amharic Bible) | 1,335,446 sent. / 18,933,305 tokens | 1,010,590 sent. / 366,654 unigrams | 9,996,057 |
| HaBiT (Amharic) | Web-crawled pages (unedited web text) | 1,197,880 sent. / 17,605,866 tokens | 873,426 sent. / 350,789 unigrams | 8,302,152 |
| BNC (English) | British National Corpus v3 (cross-lingual benchmark) | 5,847,803 sent. / 97,111,951 tokens | 5,690,343 sent. / 228,999 unigrams | 40,168,232 |

* **Amharic Test Corpus (Gezmu et al., 2017):** 367 sentences with 287 tagged non-word errors, deduplicated to 252 unique non-word misspellings for fair comparison against context-blind baselines.
* **English Test Corpus (Mitton, 1985 / Holbrook, 1964):** 1,043 unique non-word errors from *English for the Rejected* (handwritten secondary school essays preserving full sentence context).

## Evaluation
* **Baselines:** GNU Aspell and Hunspell (via PyEnchant).
* **Detection Metrics (Binary Classification):** Precision, Recall, and $F_1$ defined over valid-word identification ($TP$ = correctly identified valid words, $FP$ = missed misspellings, $FN$ = wrongly flagged valid words, $TN$ = correctly flagged misspellings). Recall directly reflects vocabulary coverage after frequency thresholding.
* **Correction Ranking Metric:** Top-$k$ suggestion accuracy ($k = 1 \dots 5$), measuring how often the intended word appears in the top-$k$ candidates (with Top-1 being critical for automatic correction).

## Key results
**Detection Performance on English (BNC vs. Baselines):**

| Metric | Proposed (BNC) | Aspell | Hunspell |
| :--- | :---: | :---: | :---: |
| Precision | 95.4% | 99.2% | 97.8% |
| Recall | 96.1% | 95.4% | 95.3% |
| $F_1$ | 95.7% | 97.3% | 96.6% |

**Amharic Correction Accuracy (Curated CACO vs. Web-Crawled HaBiT vs. Baselines):**

| Rank | Proposed (CACO) | Proposed (HaBiT) | Aspell | Hunspell |
| :--- | :---: | :---: | :---: | :---: |
| Top-1 | 52.0% | 42.9% | 33.7% | 16.7% |
| Top-2 | 67.5% | 61.9% | 45.2% | 26.6% |
| Top-3 | 73.8% | 69.4% | 53.2% | 29.0% |
| Top-4 | 75.8% | 73.8% | 59.9% | 33.7% |
| Top-5 | 77.0% | 75.4% | 61.9% | 34.1% |

**English Correction Accuracy (Cross-Lingual Portability, BNC vs. Baselines):**

| Rank | Proposed (BNC) | Aspell | Hunspell |
| :--- | :---: | :---: | :---: |
| Top-1 | 56.6% | 27.4% | 26.7% |
| Top-2 | 66.0% | 36.0% | 38.8% |
| Top-3 | 70.3% | 50.1% | 46.8% |
| Top-4 | 72.3% | 55.7% | 52.7% |
| Top-5 | 73.5% | 60.5% | 56.4% |

* **Key Takeaways:**
  * Context-aware noisy-channel ranking substantially outperformed static dictionary baselines (Aspell and Hunspell) in both Amharic and English, particularly at Top-1.
  * Corpus quality had a major impact: the curated CACO corpus beat web-crawled HaBiT by 9.1 percentage points at Top-1 (52.0% vs. 42.9%).

## Strengths
* Portable, corpus-driven architecture that requires no handcrafted morphological rules, demonstrated across both Amharic and English.
* Contextual trigram scoring delivers large Top-$k$ ranking gains over isolated-word baselines.
* Includes a practical term-splitting fallback for run-on words (missing spaces).
* Clearly isolates the impact of corpus quality (curated CACO vs. noisy web-crawled HaBiT).

## Weaknesses
* **OOV ceiling from corpus cleaning & frequency thresholding:** Two distinct steps shrink vocabulary coverage: (1) during corpus preparation, every sentence containing a hapax legomenon (single-occurrence word) is deleted; and (2) during vocabulary construction, tokens below a frequency threshold ($< 8$ in CACO, $< 7$ in HaBiT) are excluded from the frequent-term list. Together, they remove valid rare Amharic morphological inflections and proper nouns.
* **No real-word error correction:** Only detects and corrects non-words absent from the vocabulary.
* **Edit distance $\le 2$ cutoff:** Fails to generate candidates for long, heavily affixed Amharic words with 3+ errors (unless they are run-on words).
* **Typing-oriented, cross-lingual error-model mismatch:** Borrowing Norvig's English QWERTY typing error model does not model Amharic visual character confusions and ignores Amharic-specific phonetic confusions and multi-keystroke IME quirks.
* **Homophone erasure:** Aggressive homophone folding discards valid orthographic distinctions.
* **Error-free context assumption:** Equation 1 assumes preceding words ($w_1 \dots w_{n-1}$) are correct; adjacent errors degrade trigram scoring.

## Relevance to our project
* **Noisy-channel framework & language modeling:** The noisy-channel architecture and trigram language model transfer well, and CACO's lead over HaBiT shows that curated Amharic corpora matter for training the LM. However, the QWERTY typing error model must be replaced with an OCR-specific error model (e.g., visual character confusion probabilities).
* **Candidate generation & word boundaries:** Standard Damerau-Levenshtein with a hard $\le 2$ cutoff may miss multi-character OCR errors in long Amharic words, so weighted edit distance is worth investigating. The run-on word splitting fallback is directly relevant for handling OCR word-boundary merge/split errors.
* **Script handling & normalization:** Modified SERA transliteration does not transfer—our pipeline should process Ethiopic Unicode directly. Structural tokenization and selective orthographic normalization are useful, provided we avoid destructive homophone folding.
* **Gaps to address in our design:** Because frequency-derived vocabularies struggle with Amharic morphology and this method ignores real-word errors and adjacent-word errors, we need to evaluate context-based real-word correction and ways to preserve rare valid inflections.