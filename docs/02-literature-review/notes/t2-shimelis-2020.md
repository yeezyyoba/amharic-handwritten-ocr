# Amharic Spelling Error Detection and Correction System: Morphology-Based Approach (Shimelis, 2020)

**Theme:** T2
**Read by:** Leawi **Date read:** 2026-12-11
**Citation (IEEE):** M. Shimelis, “Amharic spelling error detection and correction system: Morphology-based approach,” M.S. thesis, School of Information Science, Addis Ababa University, Addis Ababa, Ethiopia, Sep. 2020.
**Link / DOI:** https://etd.aau.edu.et/items/c3fa4c12-e17d-48d6-93e5-ee276be39431

## Problem
Because Amharic is morphologically rich—with over 22,000 root words capable of generating millions of inflected forms—flat dictionary lookups are slow, incomplete, and expensive to build. Standard English-centric distance algorithms (e.g., Metaphone, unweighted Levenshtein) ignore the 2D consonant-vowel structure of the Ethiopic Fidel script, while existing morphological analyzers like HornMorpho behave unpredictably on misspelled words and do not expose partial analysis paths needed for correction. The thesis investigates a morphology-based approach to detect and correct non-word Amharic typing errors directly in Ethiopic script.

## Method
Instead of storing an exhaustive flat wordlist, the prototype (implemented in Python with a Tkinter desktop GUI) uses compact CSV-backed knowledge bases to parse words into `[Affixes + Stem]`, synthesize valid candidates, and rank them with a Fidel-aware distance metric:
* **Preprocessing & Tokenization:** Strips Ethiopic punctuation (`።`, `፣`, `፤`, `፡`, `?`, `!`) and digits, splits on whitespace, and normalizes homophonic variants where applicable.
* **CSV Knowledge Base Layer:**
  * *Stem Lexicon:* 2,398 canonical base stems/roots tagged with Part of Speech (POS: verb, noun, adjective, adverb, pronoun, preposition, conjunction) and syllable/character length.
  * *Morphological Rule Base:* 717 manually formulated rules covering 13+ major derivation and inflection classes (prefixes, suffixes, prepositions, conjunctions, and internal stem vowel-order mutations).
  * *Fidel Lookup Table:* Maps each Ethiopic character to its `(consonant_row, vowel_order_column)` coordinates on the 7-order Fidel matrix.
* **Morphological Analyzer (Error Detection):** Checks for an exact bare-stem or closed-class match first; otherwise iteratively strips candidate prefixes (e.g., `የ-`, `በ-`, `ለ-`, `ተ-`, `አስ-`) and suffixes (e.g., `-ኦች`, `-ኡ`, `-ኣችን`, `-ም`) and validates whether the remaining core matches a stored stem under an allowed internal vowel-order transformation (e.g., ሰበረ $\rightarrow$ ይሰብራል). Tokens without a valid `(Stem + Rule)` parse are flagged as non-word errors.
* **Rule-Filtered Candidate Synthesis:** To avoid brute-forcing all $2,398 \times 717$ (>1.7M) combinations, the generator prunes stems and rules by target character length ($\pm 1\text{–}2$ characters) and matching POS/affix constraints, then synthesizes grammatically valid inflected candidates.
* **Custom 2D Fidel Distance Ranker:** Ranks synthesized candidates using weighted edit operations on the Fidel chart:
  * *Horizontal (vowel-order) substitutions* (same consonant row, e.g., በ $\rightarrow$ ቡ): lower fractional penalty, reflecting common single-keystroke modifier slips on Amharic keyboards.
  * *Vertical (consonant-family) substitutions* (different rows, e.g., በ $\rightarrow$ ቀ): full substitution penalty.
  * *Standard penalties* for insertions, deletions, and transpositions.

## Data
* **Knowledge Base:** 2,398 sampled stems and 717 manually encoded morphological rules derived from Amharic dictionaries and grammar textbooks (regular derivations and hyphenated/concatenated compounds only; space-separated compounds such as ትምህርት ቤት are excluded).
* **Test Dataset:** A custom, controlled test set of 1,724 Amharic words drawn from stems and morphological patterns covered by the prototype's CSV knowledge base, comprising both valid (bare and inflected) words and deliberately corrupted non-word typing errors (insertions, deletions, vowel-order and consonant-family substitutions, and transpositions).

## Evaluation
* **Setup:** Evaluated standalone as a targeted functional proof of concept with no baseline comparison (existing Amharic spell checkers were unavailable, closed-source, or lacked morphological awareness). Crucially, the test set is a controlled set of 1,724 words drawn from the system's own covered stems and rules—not an open-domain or handwritten OCR benchmark.
* **Metrics:**
  * *Detection:* Lexical precision, lexical recall, error precision, and error recall.
  * *Correction:* Suggestion generation rate—the percentage of correctly identified invalid words for which the system generated the intended correction among its suggestions (distinct from Top-1 accuracy unless explicitly defined otherwise).

## Key results
**Detection and Suggestion Performance on the Controlled Test Set (1,724 Words):**

| Metric | Result |
| :--- | :---: |
| Lexical Precision | 99% |
| Lexical Recall | 96% |
| Error Precision | 70% |
| Error Recall | 89% |
| Correct Suggestions (of correctly identified invalid words) | 70% |

* **Key Takeaways:**
  * A compact rule base (717 rules over 2,398 stems) can validate complex inflected Amharic words with high lexical precision (99%) and recall (96%) within its covered domain.
  * Suggestion generation (70% of correctly identified invalid words having the intended correction among the generated suggestions) is notably weaker than error detection (89% error recall), and should not be conflated with Top-1 accuracy. Without a language model or frequency table, morphologically valid candidates at equal Fidel distance tie and cannot be reliably disambiguated.
  * Error analysis showed that vowel-order (horizontal) substitutions were easiest to correct, whereas consonant-family (vertical) substitutions and multi-edit errors caused the sharpest accuracy drops.

## Strengths
* Directly addresses Amharic's morphological richness in native Ethiopic script without requiring a massive flat wordlist.
* Every synthesized correction candidate is guaranteed to follow a valid Amharic morphological template, avoiding non-word suggestions caused by noisy statistical corpora.
* Introduces a script-aware 2D Fidel distance metric that distinguishes vowel-order slips from consonant-family substitutions.

## Weaknesses
* **Closed-vocabulary evaluation:** The 1,724-word test set was drawn from stems and regular patterns already covered by the CSV files, making the reported metrics an upper-bound proof of concept rather than an open-domain benchmark.
* **No baseline comparison or runtime benchmarking:** Evaluated standalone without comparing against dictionary or statistical baselines, and per-word execution latency was not measured.
* **Limited coverage & manual rules:** Only 2,398 stems and 717 regular rules (unverified by a linguist); valid OOV roots, irregular derivations, and space-separated compounds are falsely flagged as errors.
* **Non-word errors only & no contextual ranking:** Real-word errors are out of scope, and the absence of a language model prevents breaking ties between equidistant morphological candidates.
* **Typing-oriented error model:** The 2D Fidel distance weights reflect keyboard modifier slips rather than visual OCR confusions.

## Relevance to our project
* **Morphological validation as a complement:** Confirms that flat dictionaries reject legitimate Amharic inflections. Investigating morphology-aware validation or candidate constraints could help a statistical or neural post-OCR model preserve valid inflected words—though rule coverage gaps must be accounted for.
* **OCR-specific weighted edit distance:** The core insight that character substitutions should not have uniform cost is directly useful, but instead of keyboard-based Fidel row/column penalties, we should derive character-confusion weights empirically from our own baseline OCR models (while also accounting for insertions, deletions, repetitions, and word-boundary errors).
* **Separate detection vs. correction evaluation:** The gap between error detection (89% recall) and suggestion generation (70%) reinforces evaluating detection and correction separately in our experiments.
* **Contextual modeling remains essential:** Morphological validity does not guarantee contextual correctness, so language models or neural approaches are still required to handle real-word OCR errors and rank competing valid candidates.