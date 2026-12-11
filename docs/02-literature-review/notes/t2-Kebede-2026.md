# Enhancing Amharic OCR with Deep Learning Visual Model and Natural Language Post-Processing (Kebede, 2026)

**Theme:** T2
**Read by:** Leawi **Date read:** 2026-12-11
**Citation (IEEE):** B. Kebede, “Enhancing Amharic OCR with deep learning visual model and natural language post-processing,” thesis, Addis Ababa University, Addis Ababa, Ethiopia, Jul. 2026.
**Link / DOI:** https://etd.aau.edu.et/items/f354db24-1e68-4441-9110-d4cacb7df27c

## Problem
Amharic derives its vowel orders and labialized characters from ~34 base consonants through subtle visual modifications (loops, strokes, leg extensions). On noisy or degraded images, visual-only OCR models frequently confuse visually similar characters, causing single-character mistakes to cascade into high Word Error Rates (WER). Existing post-OCR pipelines—especially LLM-based ones—often operate blindly on raw OCR text without using visual uncertainty or systematic character-confusion patterns. The thesis proposes a hybrid visual-linguistic post-processing pipeline for printed Amharic text lines that gates uncertain words and re-ranks correction candidates using an empirical character confusion matrix.

## Method
The pipeline combines a visual recognizer, an offline confusion matrix, confidence-based gating, and hybrid candidate re-ranking:
* **Visual Model & Confidence Extraction:** A CNN-BiLSTM processes grayscale text-line images resized to $48 \times 128$ pixels over a 280+ character Ethiopic vocabulary. Rather than using CTC loss, target sequences are padded to a fixed length of 32 characters and trained with categorical cross-entropy loss independently at each of the 32 positions. Each slot's softmax output $c_i$ is taken directly as that character's probability, and word-level confidence is computed as the arithmetic mean $\overline{c} = \frac{1}{n}\sum_{i=1}^{n} c_i$.
* **Character-Level Confusion Matrix ($M$):** Built offline on held-out training predictions by aligning predicted and ground-truth strings via Needleman–Wunsch global alignment (using `*` as a gap token for insertions and deletions; exact match/mismatch/gap penalty weights are not specified in the thesis). Raw substitution, insertion, and deletion counts are row-normalized into conditional probabilities $\tilde{M}_{o_k, c_k}$.
* **Selective Confidence Gating ($\tau$):** Words with mean confidence $\overline{c} \ge \tau$ pass through untouched; only words with $\overline{c} < \tau$ are sent to post-processing to avoid unnecessary compute and over-correction.
* **Candidate Generation (Two Engines Compared):**
  * *SymSpell (Lexicon-Based):* Symmetric-delete lookup over a 96,191-word Amharic dictionary (max edit distance $\le 2$, context-free), returning top $K$ candidates ($K=1$ or $K=3$).
  * *DeepSeek V3 (Context-Aware LLM):* Prompted with the full OCR text line to generate $K=1$ or $K=3$ contextually coherent replacements with confidence scores, guarded by a strict character edit-distance cap (e.g., 1–2 edits) to block hallucinated paraphrases.
* **Hybrid Visual-Linguistic Re-Ranking:** For $K=3$, each candidate $w$ (including the original OCR word $w_{\text{ocr}}$) is scored via linear interpolation:

$$S(w) = \alpha \cdot s_{\text{LM}}(w) + (1 - \alpha) \cdot \overline{p}_{\text{vis}}(w \mid w_{\text{ocr}})$$

where $\overline{p}_{\text{vis}}(w \mid w_{\text{ocr}}) = \frac{1}{L}\sum_{k=1}^{L} \tilde{M}_{o_k, c_k}$ is the arithmetic mean of row-normalized confusion probabilities across Needleman–Wunsch aligned positions, and $s_{\text{LM}}(w)$ is the linguistic confidence score.

## Data
* **ADOCR Visual Dataset (Printed/Typewritten Only):** Printed Amharic text-line images (e.g., Power Geez, Visual Geez) capped at 32 characters:
  * *Visual model training:* First 100,000 samples of the ADOCR training partition (out of 337,337).
  * *Confusion matrix construction:* 10,000 held-out training samples (indices 100,001–110,000).
  * *Hyperparameter tuning ($\tau$ and $\alpha$):* 10,000 held-out training samples (indices 110,001–120,000), clean lines only.
  * *Clean test set:* 2,907 separate printed text-line images (no test-set leakage).
  * *Noisy test set:* The same 2,907 clean test images corrupted exclusively with additive zero-mean Gaussian noise ($\sigma = 0.02$) clipped to $[0, 1]$ (original ADOCR degraded images were excluded due to ground-truth mismatches).
* **Amharic Dictionary Corpus:** 96,191 unique valid Amharic words (with unigram frequencies) compiled from news, books, and web corpora, normalized and frequency-filtered for SymSpell.

## Evaluation
* **Scope:** All evaluations are conducted on printed/typewritten ADOCR text-line images (clean and synthetically corrupted with additive Gaussian noise $\sigma = 0.02$), not handwritten text.
* **Systems Compared:** (1) Raw CNN-BiLSTM baseline, (2) SymSpell ($K=1$ vs. $K=3$ + confusion matrix), (3) DeepSeek V3 unconstrained, and (4) DeepSeek V3 + edit-distance constraint + confusion re-ranking.
* **Metrics:** Character Error Rate (CER) and Word Error Rate (WER) across both Clean and Noisy (Gaussian $\sigma = 0.02$) ADOCR test sets, alongside validation grid searches for $\tau$ and $\alpha$.

## Key results
**Tuned Hyperparameters Across Experimental Setups (Clean Validation Set):**

| Setup | Optimal $\tau$ | Optimal $\alpha$ |
| :--- | :---: | :---: |
| SymSpell ($K=1$, no confusion matrix) | 0.70 | — |
| SymSpell ($K=3$ + confusion matrix) | 0.71–0.72 | 0.05 |
| DeepSeek V3 ($K=1$, 1-edit cap, no confusion matrix) | 0.86 | — |
| DeepSeek V3 ($K=3$, 2-edit cap + confusion matrix) | 0.873 | 0.05 |

**Qualitative Performance Patterns Across Clean vs. Noisy ADOCR:**

| Condition | Raw OCR Baseline | SymSpell ($K=1 \rightarrow K=3$) | DeepSeek V3 (Constrained, $K=1 \rightarrow K=3$) |
| :--- | :--- | :--- | :--- |
| Clean ADOCR | Very low CER (~1–2%) and low WER (~5–8%) | Slight gain at optimal $\tau$; risks WER regression at high $\tau$ due to OOV inflections | Best overall WER, resolving residual single-character errors via line context |
| Noisy ADOCR (Gaussian $\sigma=0.02$) | Steep CER and WER degradation | Substantial WER drop; $K=3$ + confusion matrix beats $K=1$ | Largest CER & WER reduction overall, outperforming SymSpell on context-dependent inflections |

* **Key Takeaways:**
  * *Multi-candidate re-ranking ($K=3$) outperforms $K=1$:* Generating 3 candidates lets the confusion matrix promote a #2 or #3 linguistic suggestion that better matches the visual strokes.
  * *Constrained LLM vs. unconstrained LLM:* Unconstrained DeepSeek V3 degraded WER by paraphrasing, substituting visually unrelated synonyms, or editing adjacent high-confidence words. Adding a strict edit-distance cap plus confusion re-ranking eliminated these hallucinations.
  * *Heavy reliance on visual evidence ($\alpha = 0.05$):* Because DeepSeek's returned confidence scores were very close to one another, grid search assigned 95% weight to the confusion matrix and only 5% to $s_{\text{LM}}(w)$.

## Strengths
* Cleanly separates visual training, confusion-matrix construction, hyperparameter tuning, and testing without test-set leakage.
* Demonstrates that selective confidence gating ($\tau$) protects clean high-confidence words from over-correction.
* Shows empirically how combining edit-distance guardrails with an OCR confusion matrix tames LLM hallucinations and improves multi-candidate ($K=3$) re-ranking.

## Weaknesses
* **Printed fonts & single noise type only:** Evaluated strictly on clean printed fonts and additive Gaussian noise ($\sigma = 0.02$); handwriting, cursive ligatures, blur, skew, and uneven spacing are untested.
* **Non-CTC fixed-slot architecture:** Uses 32-character padded cross-entropy rather than CTC or autoregressive decoding, so its fixed-position character confidence method is not directly interchangeable with the confidence outputs of CTC-based CRNN or TrOCR models.
* **Underspecified implementation details:** Omits Needleman–Wunsch match/mismatch/gap weights and does not document how DeepSeek's confidence scores $s_{\text{LM}}(w)$ are extracted or normalized (likely prompt self-reported rather than API logprobs).
* **Arithmetic mean visual score:** Averaging raw confusion probabilities rather than summing log probabilities only penalizes an impossible substitution ($\tilde{M}=0$) by $1/L$, forcing reliance on hard edit-distance caps.
* **Short context & API constraints:** 32-character lines (~4–6 words) limit LLM context, and querying DeepSeek V3 introduces latency and connectivity requirements unsuitable for offline mobile deployment.
* **Overconfident errors & OOV lexicon:** Mean word confidence can miss confident-but-wrong predictions, while the 96,191-word SymSpell dictionary still misses valid Amharic inflections.

## Relevance to our project
* **Confidence gating & CTC/TrOCR adaptation:** Selective gating ($\tau$) is a strong design pattern to prevent over-correction, but their fixed-position 32-slot confidence method is not directly interchangeable with the confidence outputs of our CTC-based CRNN or autoregressive TrOCR models. We need to design frame-aggregated CTC confidence for CRNN (comparing mean, minimum, and low-confidence-character counts) and sequence/token-level confidence for TrOCR, then tune $\tau$ independently for each model on our handwritten validation set.
* **Empirical OCR confusion matrix & multi-candidate re-ranking:** Using an empirical confusion matrix to re-rank $K > 1$ candidates is directly applicable—and far better suited to handwriting than keyboard-based edit distances. However, we must build the matrix from our own handwritten OCR validation errors, define explicit Needleman–Wunsch weights, and consider log-probability aggregation over arithmetic means.
* **Guardrails & mobile constraints:** The hallucination analysis confirms that any neural/LLM post-processor needs strict edit-distance or visual-similarity constraints. Because DeepSeek V3 API calls add latency and network dependency, lightweight local alternatives (or compact neural/statistical models) are more practical for our mobile application.
* **Noise & domain gap:** Printed-font confusion matrices and Gaussian noise ($\sigma = 0.02$) do not capture handwritten Amharic variability, so synthetic data or error simulation for our project must reflect actual handwritten recognition errors.