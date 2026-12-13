# CHAPTER 2: LITERATURE REVIEW AND RELATED WORK

## 2.1 Introduction

This chapter reviews the knowledge and prior work on which the proposed handwritten Amharic text recognition application is built. Sources were selected for direct relevance to four themes: recognition models for handwritten text, Amharic and Ethiopic recognition studies and datasets, post-OCR and Amharic spelling correction, and mobile OCR systems. Recent work, mostly from 2020 to 2026, is reviewed alongside the foundational papers on which current recognition models rest. Statements in this chapter about what has or has not been done refer to the studies reviewed here.

Section 2.2 introduces the fundamental concepts of optical character recognition (OCR), handwritten text recognition (HTR) and the Ethiopic script. Section 2.3 explains the deep learning architectures used for HTR, including the Convolutional Recurrent Neural Network trained with Connectionist Temporal Classification (CRNN+CTC), the primary model of this project, and TrOCR, the Transformer-based model that the approved proposal includes as a comparison if time and computing resources allow. Section 2.4 covers Amharic natural language processing (NLP) and the correction of recognition errors. Section 2.5 examines handwritten Amharic datasets, with particular attention to the two datasets used in this project, Fidel and AHL-D 29K. Section 2.6 defines the evaluation metrics. Section 2.7 reviews related studies and existing systems, Section 2.8 compares them on common criteria, and Section 2.9 summarizes the evidence, states the research and development gap, and links each part of the gap to the objectives of the approved proposal.

## 2.2 Background and Fundamental Concepts

### 2.2.1 Optical Character Recognition (OCR)

Optical character recognition (OCR) converts an image of text into machine-readable characters. A typical OCR pipeline acquires an image, prepares it (for example by correcting skew and separating text from background), locates text lines, recognizes the characters in each line, and then post-processes the output [1]. Recognition errors that remain in the output reduce the value of the text for search, editing and later language processing, which is why post-OCR processing is studied as a separate problem [2]. For Amharic, recognition of typed text is far more accurate than recognition of handwriting [1], and the on-device recognition engine used by several of the mobile applications reviewed, Google ML Kit, does not support the Ethiopic script [3].

### 2.2.2 Handwritten Text Recognition (HTR)

Handwritten text recognition (HTR) is the recognition of handwriting from images. Offline HTR, the focus of this project, works on a static image of finished writing rather than on pen movements. It is harder than printed OCR because character shapes, size, slant and spacing vary from writer to writer and even within one writer’s text [1], [4]. Character boundaries are often unclear, so segmenting a word into characters before recognizing them is unreliable. Modern HTR systems therefore recognize a whole word or text line as a sequence, without explicit character segmentation [5], [6]. Line-level recognition keeps the context between words and requires the model to produce word boundaries itself [1]. The gap between printed and handwritten recognition is large even for the same system and language: in the Fidel benchmark, the best system’s error rate on handwritten lines was about ten times its error rate on typed lines (Section 2.7.2).

### 2.2.3 Characteristics of the Ethiopic (Fidel) Script

Amharic is written in the Ethiopic script, known as Fidel, which is an abugida: each character represents a consonant combined with a vowel. Characters are organized in families that share a base consonant, about 34 of them for Amharic, and each family has seven orders that can be arranged as a consonant-by-vowel matrix [7], [8]. The derived characters differ from the base character by a small added stroke, ring or change of leg length [4], [7]. Abdurahman et al. describe the script used for Amharic as having 238 core characters and 27 labialized characters, which add a “wa” sound to the consonant (for example ሏ and ቋ) [4]. The script also has its own punctuation, including the word separator ፡, the full stop ።, the comma ፣ and the semicolon ፤ [8], and its own numerals (for example ፩, ፪ and ፲).

Three properties of the script matter for recognition. First, the character set is large: AHWR-Net used 301 output symbols for Amharic words [4], and the printed-text recognizer of Kebede used more than 280 [7]. Second, characters within one family differ by small marks, so a model must notice small strokes to choose the correct order [1], [4], [7]. Third, some characters are pronounced the same in Amharic, for example ሀ, ሐ and ኀ, and Amharic spelling-correction systems treat them as variants of one another [8], [9]. A writer may use any of these forms, which affects both the labels in a dataset and the design of any spelling correction.

### 2.2.4 Challenges in Handwritten Amharic Text Recognition

The reviewed Amharic and Ethiopic studies report the same main challenges. Visually similar characters are the most frequently named source of error [1], [4], [7], [10]. Handwriting adds variation between writers, disconnected character parts, overlapping characters and ligatures [4], [10]. At line level, uneven spacing causes merged or split words, and models often recognize the base consonant correctly but choose the wrong order [1]. Characters that appear rarely in the training data are recognized less reliably [10].

Data is a further challenge. Until recently, Amharic handwriting datasets were small and mostly at character or word level [1]. Characters, words and lines also give results that cannot be compared directly, because a line-level model must also handle spaces and longer sequences [4]. Finally, an application used on phones receives photographs rather than flat scans: images may be blurred, dim, skewed or reflective, conditions that scanned datasets do not cover [11].

### 2.2.5 Image Processing and Preprocessing for Handwritten Text Recognition

Preprocessing prepares images so that the recognizer sees consistent input. The reviewed studies use a common set of steps: conversion to grayscale or binary images, deskewing, line segmentation, and resizing to a fixed height [1], [4], [6], [10]. The Fidel dataset was built by deskewing, binarizing and segmenting scanned forms into lines [1]. AHWR-Net binarized word images and segmented lines with A* path planning and words with a scale-space algorithm [4].

The evidence on these steps is not uniform. Binarization is standard in older pipelines, but in the Old Nepali study it increased the character error rate (CER, Section 2.6.1) from 0.089 to 0.098 [12]. Resizing also involves a trade-off: TrOCR resizes every line to 384 × 384 pixels [13], although the average Old Nepali line image was 1593 × 133 pixels, and the few lines longer than 120 characters (26 of 3,100) had a much higher error rate [12]. Data augmentation (rotation, blur, noise, erosion, dilation and scaling) is the step with the most consistent benefit. It gave the largest single gain in the Old Nepali study (CER 0.084 to 0.056) [12] and lowered the error of most AHWR-Net models [4], although it raised the CER of one AHWR-Net model (VGG-19 at 64 × 256, from 3.51% to 5.43%) [4]. For phone images, Wang et al. scored blur, lighting, contrast, skew, reflection and completeness before recognition and asked for a new photo when quality was poor; removing this check lowered exact-match accuracy from 94.1% to 91.8% on their printed reports [11].

### 2.2.6 Deep Learning Approaches for Handwritten Text Recognition

Earlier Amharic handwriting work included systems based on hidden Markov models, such as the one with which AHWR-Net compares its results [4]. Deep learning replaced these with models that learn features directly from images. Two families dominate current HTR. The first combines a convolutional neural network (CNN) for visual features with a recurrent network and is trained with CTC [5], [6]. The second uses Transformer self-attention in an encoder–decoder that generates the text one token at a time, as in TrOCR [13] and in GCSEN, a gated convolution and stacked self-attention encoder–decoder model for Ethiopic text [10]. Section 2.3 explains both families.

## 2.3 Deep Learning Architectures for Handwritten Text Recognition

### 2.3.1 Convolutional Neural Networks (CNN)

A convolutional neural network extracts visual features with stacked convolution layers, which apply small learned filters across the image, and pooling layers, which reduce its resolution. In text recognition, the convolution layers turn a line image into feature maps in which each column describes a narrow vertical slice of the line [6]. CRNN uses VGG-style convolution layers with batch normalization, and uses pooling windows that shrink the height more than the width so that narrow characters keep enough horizontal detail [6]. Gated convolutions, which learn which features to pass on, are used in the FLOR++ and Bluche models and in GCSEN [10].

The main advantage of CNNs is that they learn visual features directly from the images, so no hand-designed features are needed, and the same filters are applied across the whole line [6]. The choice of CNN matters: in AHWR-Net, four feature extractors (a custom CNN, ResNet-50, DenseNet-121 and VGG-19) under the same recurrent layers gave CERs from 1.15% to 5.46% with augmentation [4]. For this project, CNNs are relevant because they must capture the small stroke differences between Fidel characters. Their limitation is a local view: each feature describes only a small region of the line, so the model needs a sequence component to use the wider context of the line [6].

### 2.3.2 Recurrent Neural Networks (RNN) and Bidirectional LSTM

A recurrent neural network (RNN) reads a sequence one step at a time and keeps an internal state, so each output can depend on earlier inputs. Long short-term memory (LSTM) units are recurrent units designed to keep information over long sequences, and a bidirectional LSTM (BiLSTM) runs one LSTM left to right and another right to left, so the prediction at each position uses context from both sides [5], [6]. CRNN stacks two BiLSTM layers on top of the CNN features [6]. A gated recurrent unit (GRU) is a simpler gated alternative: AHWR-Net compared BiLSTM and Bi-GRU layers and used two Bi-GRU layers in its final models [4].

The advantage of bidirectional recurrent layers is that they use the context on both sides of each position, which helps when a character is easier to interpret given its neighbors, and they can be trained on unsegmented sequences with CTC [5], [6]. This makes them relevant to line-level recognition of Fidel, where neighboring characters and spaces must be resolved together. Their limitation is that context must pass through the sequence one step at a time, which is the motivation for the self-attention models in Section 2.3.5.

### 2.3.3 Connectionist Temporal Classification (CTC)

CTC allows a network to be trained on images labeled only with their text, without marking where each character is. The network outputs a probability distribution over all characters plus an extra “blank” symbol at every time step (frame). A path is one choice of symbol per frame, and a mapping function removes repeated symbols and then blanks, so that several paths map to the same text. The probability of a text is the sum of the probabilities of all paths that map to it, computed efficiently with a forward–backward algorithm, and training minimizes the negative log of this probability [5]. At inference time, best-path decoding takes the most likely symbol at each frame and applies the mapping, while prefix or beam search explores several candidates [5].

The advantage of CTC is that it removes the need for character segmentation, which is unreliable for handwriting [5]. It also has two limitations that matter for this project. It constrains the label length: the number of output frames must be at least the length of the text, and repeated characters need a blank between them [5], so the longest labels in the datasets (Section 2.5.4) set a requirement for the model design. In addition, CTC assumes that the outputs at different frames are conditionally independent and does not explicitly model dependencies between labels [5]. Errors that depend on language context are therefore left for a separate correction step (Section 2.4).

### 2.3.4 Convolutional Recurrent Neural Network with CTC (CRNN+CTC)

The Convolutional Recurrent Neural Network (CRNN) combines the three components above in one network trained end to end with a single loss: convolution layers extract features, a map-to-sequence step turns the feature map into a left-to-right sequence of columns, two BiLSTM layers model the sequence, and a CTC layer produces the transcription [6]. It needs no character segmentation and no fixed word list, and it has 8.3 million parameters (33 MB), far fewer than dictionary-based models of 304 to 490 million parameters [6]. Trained only on synthetic word images, it reached 78.2% to 89.4% word accuracy without a lexicon on four scene-text benchmarks [6].

CRNN+CTC is the most widely used architecture in the Ethiopic studies reviewed. AHWR-Net applied it to handwritten Amharic words [4], three of the four models compared by Tadesse et al. were recurrent CTC models [10], and DocTR’s CRNN-VGG16, which uses a VGG16 feature extractor, a bidirectional LSTM and CTC [14], is among the systems evaluated in the Fidel benchmark [1]. Its advantages are compactness, speed and end-to-end training without segmentation [6]. Its limitations are the CTC independence assumption and the step-by-step passing of context in its recurrent layers. The original paper tested only Latin scene text and music scores, with single runs, so its suitability for other scripts rests on later studies such as AHWR-Net [4], [6]. For this project, the small size suits an application that must respond quickly, which is why CRNN+CTC is the primary model.

### 2.3.5 Transformer-Based Recognition and TrOCR

Transformers replace recurrence with self-attention, in which every position of a sequence is related directly to every other position, so long-range context is available in one step [13]. TrOCR applies this to OCR with an image Transformer encoder, which splits the image into 16 × 16 patches, and a text Transformer decoder that generates wordpiece tokens one at a time [13]. Both parts start from pre-trained models, and the recognizer is then pre-trained on 684 million synthetic printed lines and 17.9 million synthetic handwritten lines before fine-tuning [13]. The ablation in the paper shows that this pre-training, not the architecture alone, produces most of the gain: on the SROIE receipt benchmark, F1 rose from 38.24 when trained from scratch to 95.84 with both pre-training stages and augmentation [13]. On the IAM handwriting benchmark TrOCR-large reached 2.89% CER, while a self-attention CTC model in the same table, trained with additional internal data and an external language model, reached 2.75% [13]. The CRNN baseline in that paper reached only F1 36.09 on SROIE, so the comparison does not show that CTC models are weaker in general. The three model sizes range from 62 to 558 million parameters [13].

Two studies apply Transformers to non-Latin scripts with little data. Sarawgi et al. adapted TrOCR to Old Nepali manuscripts in Devanagari with only 3,100 handwritten lines. Staged training (synthetic, printed, then handwritten lines), label normalization and augmentation reduced CER from 0.096 to 0.056, a larger encoder brought it to 0.049, and changing the decoder or tokenizer moved CER only between 0.082 and 0.087 [12]. Tadesse et al. replaced the recurrent layers with a six-layer Transformer encoder and decoder for Ethiopic text (GCSEN), with a small advantage over CTC models on their data (Section 2.7.2) [10].

The advantages of TrOCR are strong context modeling and the availability of pre-trained weights [13]. Its limitations are size, slower generation, dependence on large pre-training corpora, and a tokenizer built for Latin text, which must be adapted for Fidel [12], [13]. Among the handwritten Ethiopic studies reviewed, none compares a Transformer with a CTC model under the same split and budget on Fidel. This is why TrOCR is included in this project as a comparison model and not as the primary model.

## 2.4 Amharic Text Processing and Error Correction

### 2.4.1 Overview of Amharic Natural Language Processing

Amharic is a morphologically rich Semitic language: a word is built from a stem with prefixes, suffixes and changes of vowel order, so a small number of roots produces a very large number of inflected forms. Shimelis reports more than 22,000 root words capable of generating millions of inflected forms, and gives examples such as the change from ሰበረ to ይሰብራል [8], [9]. As a result, an exhaustive word list for Amharic is impractical to build, and a word list of any realistic size rejects many valid forms [8], [9].

Three kinds of resources support Amharic text processing in the reviewed work. Text corpora include the curated CACO corpus of newspapers, magazines, novels and other books and the web-crawled HaBiT corpus [9], as well as the amWaC and CC-100 corpora used to build the Fidel dataset [1]. Word lists include a 96,191-word frequency dictionary compiled from news, books and web text [7]. Morphological knowledge includes analyzers such as HornMorpho, which, however, behave unpredictably on misspelled words [8], and hand-written rule bases such as the 2,398 stems and 717 rules of Shimelis [8]. Corpus quality matters: Gezmu et al. found that a language model trained on the curated CACO corpus outperformed one trained on web-crawled HaBiT text [9].

### 2.4.2 Common Errors in Handwritten Amharic Text Recognition

The errors that recognizers make on Amharic fall into four groups. Substitution of visually similar characters is reported in every Ethiopic recognition study reviewed [1], [4], [10]. A special case is the wrong order: the base consonant is recognized correctly but the wrong member of its family is chosen [1]. Word boundary errors, where spaces are dropped or inserted so that words merge or split, are common at line level [1]. Insertions and deletions of characters occur when strokes are disconnected or overlapping [4]. Comparable patterns appear in other scripts: in the Old Nepali study, 10 of 80 characters caused 55.9% of the errors, with the space and a diacritic-like mark as the two largest sources [12].

Two distinctions from the correction literature help to classify these errors. A non-word error produces a string that is not a valid word, while a real-word error produces a valid word that is wrong in context; a dictionary check can detect only the first kind [2], [9]. OCR errors also differ in origin from the typing errors that Amharic spell checkers target. Typing errors follow keyboard and input-method slips [8], [9], whereas recognition errors follow visual similarity between characters [7], [15]. A correction method designed for typing errors therefore cannot be assumed to suit recognition errors. The groups also need different treatment: a similar-character or wrong-order error inside a word can often be fixed one word at a time, while a merge or split error changes the number of words [16], [17].

### 2.4.3 Text Normalization and Character-Level Processing

Normalization makes the reference text and the recognizer output consistent before training, correction and scoring. Amharic spelling-correction systems strip or standardize punctuation and numbers and fold characters that are pronounced the same, such as ሐ and ኀ, into one form such as ሀ [8], [9]. The Old Nepali study normalized extra spaces, bullets and other symbols in its labels, which reduced CER from 0.089 to 0.084, and removed zero-width Unicode characters before scoring [12].

Normalization has a cost. Folding variant characters removes distinctions that are valid in written Amharic, so a corrected text may no longer match what the writer wrote [9]. For a recognition application whose output users will read and edit, variant characters should therefore be preserved in the output, and any folding should be limited to internal steps such as dictionary lookup, with the decision documented. Normalization also changes the scores: the word error rate (WER, Section 2.6.2) depends on where spaces fall, and the Fidel labels contain double spaces in most lines (Section 2.5.4). Character-level processing, which treats the space as one more character, is used by the stronger correction methods because it handles word boundaries and unseen word forms in the same model [15], [16], [18].

### 2.4.4 Dictionary-Based Error Correction

Dictionary-based correction checks each recognized word against a word list and replaces words that are not found with the closest entries, usually measured by edit distance and ranked by word frequency or by how likely each character confusion is [2]. CRNN offers a similar lexicon mode that searches a lexicon with a BK-tree within an edit distance of three [6]. These methods are fast, need little data and work well for isolated non-word errors [2]. Drobac et al. applied weighted character replacement rules with a lexicon to historical Finnish and kept only rules that appeared at least a set number of times, which protected correct words but gave small gains of about 0.1 to 0.4 points of character accuracy [17].

For Amharic, two refinements of the dictionary approach have been studied. Shimelis replaced a flat word list with a morphological analyzer that strips prefixes and suffixes and checks the remaining stem, generated only grammatically valid candidates, and ranked them with a distance that charges less for a change of vowel order than for a change of consonant [8]. On a controlled test set of 1,724 words drawn from the system’s own stems and rules, it reached 99% lexical precision, 96% lexical recall and 89% error recall, but the intended correction appeared among its suggestions for only 70% of the detected errors [8]. Kebede used SymSpell, a fast edit-distance search over a 96,191-word dictionary, as one of two candidate generators for printed Amharic OCR [7].

The limitations of dictionary methods are well documented. They cannot fix real-word errors, they fail on split or merged words, and their coverage is limited by the word list [2]. For Amharic, a dictionary of any realistic size rejects valid inflected forms [7], [9], and even a morphological analyzer covers only the stems and rules it contains, without ranking candidates by context [8]. Because Drobac et al. corrected tokens one at a time, they could not fix extra spaces, which were the most frequent error of one of their models [17].

### 2.4.5 Language Model-Based Text Correction

Language model-based correction uses the surrounding text to choose among candidates. In the noisy-channel formulation, the corrected text is the one that maximizes the product of an error model, the probability that the recognizer or typist produces the observed text from a given true text, and a language model, the probability of the true text in the language [2], [16]. Gezmu et al. built such a corrector for Amharic with a word trigram language model, a keyboard-based error model and a fallback that splits run-on words at missing spaces [9]. On 252 unique Amharic misspellings, its first suggestion was correct in 52.0% of cases, against 33.7% for Aspell and 16.7% for Hunspell [9]. Its error model, however, describes typing slips and not visual confusions, it handles non-word errors only, and its frequency threshold removes rare but valid inflections from the vocabulary [9]. Kolak and Resnik built a noisy-channel model at character level for low-resource OCR, treating spaces as ordinary characters so that word merges and splits are corrected in the same model; it reduced the WER of English OCR on Igbo text from 35.44% to 7.11% [16].

Neural models treat correction as translation from noisy to clean text, and recent work trains them on synthetic errors because aligned training pairs are scarce. Duong et al. found that errors produced by a learned error generator outperformed random errors for Finnish, and that one or two words of context helped [18]. Guan and Greene found that errors based on real OCR confusion statistics or on glyph similarity outperformed random errors in eight languages, with the byte-level model ByT5 performing best overall [15].

Kebede applied these ideas directly to Amharic OCR post-processing, on printed text lines [7]. The system passes words with high visual confidence through unchanged and sends only uncertain words to correction. Candidates come either from the SymSpell dictionary or from a large language model (LLM), DeepSeek V3, limited to small edits, and are re-ranked by combining a language score with a character confusion matrix built from the recognizer’s own errors on held-out data [7]. An unconstrained LLM made the output worse by paraphrasing and replacing words with visually unrelated synonyms, while the constrained LLM with confusion-based re-ranking gave the best results, and the tuned system gave 95% of the weight to visual evidence [7]. On 2,907 clean printed test lines, the constrained LLM with re-ranking reduced CER from 2.54% to 1.47% and WER from 10.16% to 6.53%. On the same lines with added Gaussian noise, it reduced CER from 8.50% to 4.94% and WER to 19.09%, while the SymSpell version reached 2.31% and 8.01% CER [7]. The thesis gives the noisy baseline WER as 30.92% in one table and 27.60% in others [7]. This shows directly why a language model alone is not enough: it may choose a fluent word that does not match the handwriting, so visual evidence must constrain its choice. The study used printed lines and one type of synthetic noise, a recognizer that is not trained with CTC, and an online LLM service, so its results do not transfer directly to handwriting or to an application that may run without a connection [7].

The main risk of language model-based correction is overcorrection, where correct words are changed into wrong ones. Duong et al. preserved only 92.75% of originally correct words and could not improve on the strongest OCR engine they tested (88.29% word accuracy) [18], and 25.37% of Irish sentences became worse after correction in the study of Guan and Greene [15]. Confidence gating, which leaves confident words untouched, is one way to limit this risk [7].

## 2.5 Handwritten Amharic Datasets

### 2.5.1 Overview of Handwritten Amharic OCR Datasets

Table 2.1 summarizes the handwritten Amharic and Ethiopic datasets found in this review. Earlier datasets, such as HARD-I (Handwritten Amharic text Recognition Dataset) [4] and the handwritten Ethiopic text-line and word datasets HETD and HEWD [10], were collected for single studies, are small, and work at word level or provide no validation split. Two recent line-level datasets, Fidel [1], [19] and AHL-D 29K [20], are much larger and publish a writer identifier for every handwritten line, which makes it possible to build or check splits that keep test writers out of training.

**Table 2.1:** Handwritten Amharic and Ethiopic datasets reviewed (compiled from [1], [4], [10], [19], [20])

| Dataset | Unit | Size (images) | Writers (count) | Split (train/validation/test) | Availability and license |
|---|---|---|---|---|---|
| HARD-I [4] | Word | 12,064 | 60 | 80/10/10; writer separation not stated | Authors’ website; no license stated |
| HETD and HEWD [10] | Line and word | 2,800 lines; 10,540 words | 250 | 80/20; no validation split | Authors’ code and data repository; no license stated |
| Fidel, handwritten subset [1], [19] | Line | 40,855 | 411 | Paper: writer-disjoint, about 70/15/15. Release: training and test files only, with every test writer also in training | Hugging Face [19]; CC BY-NC-SA 4.0 (handwritten transcriptions) |
| AHL-D 29K [20] | Line | 29,947 | 180 (144 / 18 / 18) | 23,911 / 3,046 / 2,990; writer-disjoint by writer identifiers | Hugging Face [20]; CC BY-NC 4.0 |

### 2.5.2 Fidel Handwritten Amharic OCR Dataset

Fidel is a sentence-level Amharic OCR dataset with handwritten, typed and synthetic line images [1]. Its handwritten subset contains 40,855 lines written by 411 native Amharic writers recruited through universities in Addis Ababa. The writers copied sentences from the amWaC corpus, chosen to cover the Ethiopic characters, onto standard forms, which were scanned, deskewed, binarized, segmented into lines and aligned with their transcriptions [1]. The dataset also contains 28,342 typed lines and 297,810 synthetic lines in the paper [1]; the public release lists 61,530 synthetic samples [19]. The paper describes a writer-disjoint split of the handwritten data, with about 70% of writers for training, 15% for validation and 15% for testing, and near-duplicate text filtered between training and test sets [1]. The public release provides only a training file and a test file, with no validation file, and gives a writer number for almost every handwritten line in both [19]. The group checked these writer numbers with the script ml/src/char_coverage.py and found that the released files do not follow the writer-disjoint design: all 412 writer numbers in the test file also occur in the training file, and 6,005 of the 6,035 handwritten test lines were written by writers who also appear in training, while the remaining 30 have no writer number. A model evaluated on the released test file is therefore tested mostly on writers it has already seen. The paper does not make clear whether its benchmark results were computed on this released split; if they were, its handwriting figures also include writers seen in training.

The release lists the synthetic subset under CC BY 4.0, the handwritten and typed transcriptions under CC BY-NC-SA 4.0 and the original images under CC BY 4.0, although the metadata field shows MIT [19]. The non-commercial (NC) term limits use to non-commercial purposes such as academic work, and the ShareAlike (SA) term means that any cleaned or normalized version of the handwritten transcriptions that is shared must carry the same license, with attribution. Because this project produces an application, the distribution of the application and of any model trained on these data will be checked against these terms. The release reports 249 distinct characters in the handwritten subset [19].

### 2.5.3 AHL-D 29K Amharic Handwritten Line Dataset

AHL-D 29K (published as AHLD-29k) is a line-level handwritten Amharic dataset released on Hugging Face in 2026 [20]. It was produced as a master’s thesis dataset at Jimma University and is released under the CC BY-NC 4.0 license [20]. It contains 29,947 line images with their transcriptions, divided into training (23,911), validation (3,046) and test (2,990) splits, and each sample carries a writer identifier [20]. File names such as P001_S01_Page01_Line01.png appear to encode participant, section, page and line [20]. Transcriptions are 4 to 77 characters long, and the training split alone contains 144 distinct writer identifiers [20].

The dataset card does not describe how the text was chosen, how the writers were recruited, how the images were captured or how the transcriptions were checked, and no accompanying paper is linked from it [20]. The card does not state whether the three splits separate writers, but the writer identifiers show that they do. The group’s check with ml/src/char_coverage.py found 144 writers in the training split and 18 in each of the validation and test splits, with no identifier shared between any two splits. As far as the identifiers are reliable, the official AHL-D 29K test split therefore measures performance on writers not seen in training, which makes AHL-D 29K the only reviewed line-level dataset whose released test split is writer-disjoint.

### 2.5.4 Dataset Characteristics, Annotation, and Character Coverage

Coverage is examined here for the character classes that matter for Amharic recognition: core syllables and labialized forms [4], Ethiopic numerals, Ethiopic punctuation, and the Latin digits and other symbols that appear in modern text. The same classes are used for the coverage analysis in Chapter 3.

Table 2.2 compares the two datasets on these classes. It counts the characters in the published transcriptions: the 34,820 Fidel handwritten lines with non-empty text in the release’s training file, and all 29,947 AHL-D 29K lines. The counts were produced with the scripts ml/src/data_prep.py, which selects the Fidel lines, and ml/src/char_coverage.py, which counts the characters, in the project repository. The test file contains the remaining 6,035 handwritten lines, so the two files together hold the 40,855 lines reported in the paper. Because the two files share their writers (Section 2.5.2), the project does not use the released files as its split. Instead, the handwritten lines of both files are pooled and divided by writer into training, validation and test sets, so that test writers are never seen during training or tuning (Chapter 3).

**Table 2.2:** Character coverage of the Fidel handwritten subset and AHL-D 29K, counted over the published transcriptions

| Character class | Fidel handwritten, training file (distinct characters / occurrences) | AHL-D 29K, all splits (distinct characters / occurrences) |
|---|---|---|
| Lines counted (lines) | 34,820 | 29,947 |
| Ethiopic syllables | 220 / 1,441,440 | 262 / 1,040,177 |
| Core syllables present (of 238) | 207 | 238 |
| Labialized forms (for example ሏ, ቋ) | 13 / 9,474 | 23 / 11,774 |
| Ethiopic numerals (፩ to ፼) | 0 / 0 | 20 / 2,988 |
| Ethiopic punctuation (፡ ። ፣ ፤ ፥ ፦) | 6 / 30,006 | 6 / 26,902 |
| Latin (Arabic) digits 0 to 9 | 10 / 13,597 | 10 / 4,683 |
| Other symbols (brackets, quotation marks, etc.) | 12 / 11,896 | 12 / 7,013 |
| Longest line (characters) | 256 | 77 |
| Mean line length (characters) | 59.8 | 44.1 |

The core and labialized rows are subsets of the syllable row. Core syllables are taken as the seven orders of the 34 base consonants ሀ ለ ሐ መ ሠ ረ ሰ ሸ ቀ በ ቨ ተ ቸ ኀ ነ ኘ አ ከ ኸ ወ ዐ ዘ ዠ የ ደ ጀ ገ ጠ ጨ ጰ ጸ ፀ ፈ ፐ, which matches the 238 core characters reported by Abdurahman et al. [4]. In AHL-D 29K, the one syllable that is neither core nor labialized is ኧ (U+12A7), which occurs 154 times, so 238 + 23 + 1 = 262.

Four findings from this count matter for the project. First, the two datasets do not cover the same characters. AHL-D 29K contains all 238 core syllables, while Fidel contains 207 and lacks 31, among them ሒ, ሓ, ሡ, ቩ, ኀ and ፐ. Every Ethiopic syllable in Fidel also occurs in AHL-D 29K, but AHL-D 29K has 42 syllables that never occur in Fidel, including labialized forms such as ቈ and ጐ. A model trained only on Fidel cannot output these characters, which partly explains why cross-dataset testing is necessary. Second, Fidel contains no Ethiopic numerals, while AHL-D 29K has all 20, in 434 lines, so a Fidel-trained model cannot read numbers written in the Ethiopic system. Third, rare labialized forms are thinly represented: the rarest syllable in Fidel still occurs 224 times, but in AHL-D 29K the labialized form ቯ occurs only once and ቈ only 37 times. Fourth, the Fidel labels need cleaning: 29,696 of the 34,820 lines contain double spaces, 29,221 end with a line-break character, and 468 contain an invisible byte-order mark. Line length also differs: the longest Fidel line has 256 characters and 104 lines have more than 100, against a maximum of 77 in AHL-D 29K, which the CTC length constraint (Section 2.3.3) must accommodate.

Both datasets provide line images with UTF-8 transcriptions and writer identifiers, which is the format both recognition models need [19], [20]. Neither publishes annotator agreement figures. Fidel describes a quality check during alignment [1], while the AHL-D 29K card does not describe annotation [20]. Label errors in either dataset would affect both training and scoring, so labels that disagree with their images will be identified and corrected or excluded during data preparation, with the number of affected lines recorded. Both datasets contain Amharic only; the Fidel writers were recruited in Addis Ababa [1], and the AHL-D 29K card gives no information on the writers’ regions [20], so regional variation in handwriting is not represented in a documented way.

### 2.5.5 Challenges and Limitations of Existing Datasets

The datasets share four limitations. The writers are drawn from narrow or undocumented groups: Fidel’s writers were recruited through universities in Addis Ababa [1], and the AHL-D 29K card does not describe its writers [20]. All handwritten data is scanned and segmented into lines, so none of it tests phone photographs or full pages [1], [20]. Older datasets are small or have unclear splits: HARD-I does not state whether the split separates writers [4], HETD has no validation split [10], and the released Fidel test file shares its writers with the training file (Section 2.5.2). Finally, character coverage differs between datasets (Table 2.2), so results on one dataset do not show how a model performs on characters that occur only in the other. These limitations mean that strong within-dataset results do not establish how a system performs for real users. This project therefore evaluates within each dataset, across the two datasets, and on a small set of handwritten pages photographed with the application during system testing, collected only after the ethical screening checklist in Appendix M has been completed and any approval it requires has been obtained.

## 2.6 Evaluation Metrics for Handwritten Text Recognition

This section defines the measures used to evaluate recognition (Sections 2.6.1 and 2.6.2) and correction (Section 2.6.3). Every comparison between recognition models or between correction methods also needs a measure of how much results vary. Several reviewed studies report a single run with no variation or significance test, which leaves small differences unexplained [6], [10], [12]. This project will therefore report the mean and spread over repeated training runs and use a significance test before claiming that one model or method is better than another, as described in Chapter 3.

### 2.6.1 Character Error Rate (CER)

CER is the standard measure of character-level recognition quality and is reported by all Ethiopic recognition studies reviewed [1], [4], [10]. It is based on the edit (Levenshtein) distance, the minimum number of character substitutions, deletions and insertions needed to turn the recognized text into the reference text [2], [5]:

*CER = (S + D + I) / N*  (2.1)

where S, D and I are the numbers of substituted, deleted and inserted characters summed over the test set, and N is the total number of characters in the reference text. Lower is better, and CER can exceed 100% when the output contains many insertions; zero-shot Surya OCR reached 184% CER on the full Fidel test set [1]. CER depends on decisions made before scoring, such as whether spaces count as characters and how the text is normalized, so these decisions must be reported with the results [12].

### 2.6.2 Word Error Rate (WER)

WER applies the same edit distance at word level:

*WER = (S_w + D_w + I_w) / N_w*  (2.2)

where S_w, D_w and I_w are the numbers of substituted, deleted and inserted words and N_w is the number of words in the reference text. A word counts as wrong if any of its characters is wrong, so WER is usually much higher than CER, as the Fidel results in Section 2.7.2 show. WER is sensitive to spacing errors, which makes it a useful measure of the word boundary errors described in Section 2.4.2. For languages with long words, some studies report character accuracy instead of word measures, because a long word can become readable without becoming fully correct [17], [18].

### 2.6.3 Evaluation of Text Correction Approaches

A correction module is evaluated by comparing CER and WER before and after correction on the same test data [2], [7], [15]. Detection and correction are separate tasks and should be scored separately: detection asks whether a wrong word was flagged, and can be scored with precision, recall and F-measure [2], [9], while correction asks whether the intended word was produced. The difference can be large; Shimelis detected 89% of errors but produced the intended correction for only 70% of them [8]. Where a corrector offers several suggestions, top-k accuracy measures how often the intended word is among the first k [9].

Overall scores can also hide damage, so the stronger studies report how many originally wrong words were fixed and how many originally correct words were kept correct [18], and the share of sentences whose error rate went down, stayed the same or went up [15]. These measures matter because correction that fixes some errors while damaging correct words may lower the overall score, as Duong et al. found on the strongest OCR engine they tested [18].

## 2.7 Review of Related Works and Existing Systems

### 2.7.1 Existing Handwritten Text Recognition Systems

Existing recognition systems fall into three groups with respect to Amharic. General-purpose open-source OCR systems can be fine-tuned for Amharic: the Fidel benchmark evaluated DocTR’s models, Surya OCR and others on Amharic, and found that Surya without fine-tuning for Amharic had error rates above 100%, while the fine-tuned systems reached the error rates discussed in Section 2.7.2 [1]. Established engines such as Tesseract and ABBYY FineReader appear as baselines in correction studies on printed text [15], [16], [17], [18]. On-device recognition services built into phone platforms differ in script support: Google ML Kit’s current text recognition supports Chinese, Devanagari, Japanese, Korean and Latin scripts [3], and the Huawei ML Kit service used by ScanNote is not described as supporting Amharic [21].

To check how available tools handle Amharic, the group tested four tools on 23 November 2026: the mobile app Ethio OCR: Scan & Translate (version 1.1.5), Google Lens, Google Drive OCR and the OCR.space API (Engine 3). The samples were one photographed page of printed Amharic and the same paragraph copied by hand, photographed with a Samsung SM-M156B phone. Three tools produced readable text from the printed page, so printed Amharic is already served by existing tools. None produced usable text from the handwritten sample; OCR.space recognized only the beginning of the handwritten paragraph. With one writer, one phone and two samples, this check indicates the problem rather than measuring it. The sample images, reference text and outputs are given in the appendix at the end of this chapter.

### 2.7.2 Related Research on Amharic and Ethiopic Script Recognition

Three studies address handwritten Ethiopic text with deep sequence models: AHWR-Net, a CRNN trained with CTC on isolated words [4]; GCSEN, a gated CNN with a six-layer Transformer encoder and decoder compared against three recurrent CTC models [10]; and the Fidel benchmark, which evaluates existing systems on line images [1]. A fourth study, by Kebede, recognizes printed Amharic lines and is reviewed with the correction work in Section 2.7.4 [7]. The three handwriting studies are compared here by how they evaluate, what errors they report, and what they show about model families (Table 2.3).

**Evaluation design.** The three studies differ in recognition unit, data size and test design, and these differences explain much of the spread in their results. AHWR-Net used HARD-I, 12,064 word images from 60 writers copying four source documents, with an 80/10/10 split that is not stated to separate writers or documents [4]. GCSEN used two datasets from 250 volunteers, HETD (2,800 lines) and HEWD (10,540 words), split 80/20 with no validation split and no statement on writer separation [10]. The Fidel paper describes a test set of writers excluded from training [1], although in the public release every test writer also appears in the training file (Section 2.5.2). On words, AHWR-Net reached 1.15% CER and 5.24% WER [4], and GCSEN 8.22% CER and 9.17% WER [10]. On lines, GCSEN reached 8.72% CER and 13.11% WER [10], and on Fidel’s handwritten lines Surya OCR reached 11.0% CER and 33.0% WER, DocTR’s CRNN-VGG16 14.9% and 42.3%, and the model the benchmark labels CRNN-Att 30.7% and 52.7% [1]. On typed Fidel lines, by contrast, the best system reached 1.0% CER [1]. The lowest handwriting error rates therefore come from the smallest datasets with the weakest documented separation between training and test data, and the figures cannot be ranked against each other. The quality of reporting also varies: GCSEN’s abstract gives a different line-level CER (9.17%) from its results table and conclusion (8.72%) [10], and the headline Fidel results (for example 2.64% CER) mix handwritten, typed and synthetic lines [1].

**Reported errors.** The studies agree on the main sources of error. All three name visually similar characters [1], [4], [10]. AHWR-Net adds disconnected character parts and cursive writing [4], GCSEN adds characters with few training samples [10], and Fidel adds wrong vowel orders and merged words [1]. Only the line-level study reports word boundary errors, because word-level data cannot show them.

**Model families.** Among the handwritten Ethiopic studies reviewed, GCSEN is the only one that compares a Transformer with CTC models on the same data. Its margin over the best CTC model (FLOR++, 8.92% CER on lines) is 0.2 points, with no repeated runs, no significance test and no parameter count for GCSEN [10]. The best Fidel system, Surya OCR, outperforms DocTR’s CRNN, but the two differ in much more than the decoder [1]. AHWR-Net shows that the CNN feature extractor and augmentation change CTC results considerably [4]. The evidence for a Transformer advantage on Ethiopic handwriting is therefore weak.

**What is missing.** None of the three handwriting studies reports results on a second, independent dataset, none evaluates phone photographs, and none applies a correction step to the recognized text [1], [4], [10].

### 2.7.3 Related Research on Deep Learning-Based Text Recognition

Section 2.3 described the CTC, CRNN and TrOCR architectures. Taken together, the studies behind them [5], [6], [13] and the Old Nepali study [12] leave the choice between the two families open for Amharic. Each comparison has a weakness: the CRNN baseline in the TrOCR paper performed poorly and the best TrOCR result on IAM was matched by a CTC model with a language model [13]; the Old Nepali study has no CTC model, one seed and a confidential test set [12]; and the original CRNN results are single runs on Latin scene text [6]. What the studies agree on is that data choices, such as synthetic pre-training, augmentation and label normalization, change results as much as the architecture does [4], [12], [13].

### 2.7.4 Related Research on NLP-Based Text Correction

Two lines of work bear on correcting Amharic recognition output: Amharic spelling correction and post-OCR correction. The Amharic spelling correctors address typing errors. Gezmu et al. used a statistical noisy-channel model trained on large corpora [9], and Shimelis used a morphological analyzer with hand-written rules [8]. The two approaches are complementary: the statistical model ranks candidates by context but loses rare valid forms to its frequency threshold, while the morphological model accepts only grammatical forms but cannot rank candidates by context [8], [9]. Both handle only non-word errors and both model keyboard slips rather than visual confusions [8], [9].

Post-OCR correction research addresses visual errors. It moved from lexicon methods to character-level statistical models and then to neural models trained on synthetic errors [2]. Kolak and Resnik showed that a character-level noisy-channel model works for low-resource languages with little training data and corrects word boundaries in the same model [16]. Drobac et al. showed that conservative rule-based correction protects correct words but gives small gains and cannot fix spacing [17]. Duong et al. and Guan and Greene showed that synthetic errors that imitate real recognition errors are a workable substitute for aligned training data [15], [18]. Kebede brought these lines together for printed Amharic, combining dictionary or constrained LLM candidates with a confusion matrix from the recognizer’s own errors and confidence gating [7].

The studies agree on four points. Visual confusion statistics outperform generic or random error models [7], [15]. Character-level processing handles word boundaries and unseen word forms [15], [16], [18]. Language models must be constrained by visual evidence to avoid fluent but wrong output [7]. Correction can make correct text worse, so it must be measured and limited [7], [15], [17], [18]. The evidence has one important limitation: every experimental study reviewed, including the Amharic ones, uses printed or typed text, and none corrects the output of a handwriting recognizer [7], [8], [9], [15]. Results on printed text cannot be assumed to hold for handwriting, where writer variation produces more errors and a different mix of errors (Section 2.7.2).

### 2.7.5 Existing Mobile OCR Applications

Three recent mobile systems were reviewed: ScanNote, an Android note-taking app that turns photographs of printed or handwritten text into editable notes [21]; DocGuard, a Flutter app that reads expiry dates from official documents [22]; and DA-ECCO (difficulty-aware edge–cloud collaborative OCR), a framework by Wang et al. for photographed field reports [11]. They are compared here by recognition engine, where recognition runs, and how users review the results.

**Recognition engine and script support.** All three rely on recognition models built for other scripts. ScanNote uses the Huawei ML Kit OCR service [21], DocGuard uses Google ML Kit on the phone and states that its dictionaries and rules are built for Latin alphabets [22], and DA-ECCO uses its own small on-device models and unnamed cloud models for printed reports and meters [11]. Because ML Kit does not support the Ethiopic script [3], none of these designs can be reused for Amharic without a recognition model of its own. The quality of their evaluation also differs: ScanNote reports 84.1% accuracy on handwriting against 54.5% for an unnamed “traditional” engine, without defining accuracy or the number of test images [21], while DocGuard and DA-ECCO report exact-match accuracy with cross-validation or a site-based split [11], [22].

**On-device, cloud and hybrid recognition.** The systems make different trade-offs on where recognition runs. DocGuard runs recognition on the phone so that identity and medical documents are not uploaded [22]. DA-ECCO measured the trade-off directly: full cloud processing was the most accurate (94.7% exact match) but the slowest (428 ms median) and uploaded 624 KB per image, while its hybrid scheme reached 94.1% at 238 ms by uploading only uncertain regions [11]. ScanNote does not state whether it uses the on-device or the cloud mode of its service [21]. Kebede’s use of an online LLM shows the same trade-off for correction: it adds response time and requires a network connection [7]. The evidence shows that the choice affects accuracy, response time, data upload and privacy, but it comes from printed text and does not settle the choice for handwritten Amharic.

**User review and correction.** All three systems let users check the result before it is used. ScanNote lets users edit, save and export notes [21], DocGuard asks the user to enter the value when its confidence is low [22], and DA-ECCO flags fields that need manual correction and asks for a new photograph when image quality is poor [11]. Asking the user to confirm uncertain output, rather than saving it silently, is the common design pattern, and it matches the confidence gating used in Amharic post-processing [7].

## 2.8 Comparative Analysis of Related Works

Two tables compare the reviewed work on the criteria of language and script, recognition approach, data, preprocessing, error correction, evaluation and results, and strengths and limitations. Table 2.3 compares the handwritten Ethiopic recognition studies, which are directly comparable in task, with separate columns for recognition unit, test writers, CER and WER. Table 2.4 compares the recognition, correction and mobile studies from other scripts or input types. Together they show that no reviewed work combines handwritten Amharic line recognition with a correction step and a mobile application, and that the reported Ethiopic error rates come from different recognition units, dataset sizes and splitting methods.

**Table 2.3:** Comparison of handwritten Ethiopic text recognition studies (compiled from [1], [4], [10], [14])

| Study and model | Unit | Data (writers) | Test writers held out | Approach | Preprocessing | Error correction | CER (%) | WER (%) | Strengths (+) and limitations (−) |
|---|---|---|---|---|---|---|---|---|---|
| AHWR-Net [4] | Word | HARD-I: 12,064 word images (60) | Not stated | CRNN+CTC; DenseNet-121 with two Bi-GRU layers | Binarization; A* line and scale-space word segmentation; augmentation | None | 1.15 | 5.24 | + Compares four CNN backbones. − Word level; split method not stated. |
| GCSEN on HEWD [10] | Word | HEWD: 10,540 word images (250) | Not stated | Gated CNN with six-layer Transformer encoder–decoder | Binarization, skew correction, OCRopus segmentation, height 50 px | None | 8.22 | 9.17 | + Same model on words and lines. − No validation split; single run. |
| GCSEN on HETD [10] | Line | HETD: 2,800 line images (250) | Not stated | As above; best CTC baseline FLOR++ at 8.92% CER | As above | None | 8.72 | 13.11 | + Transformer and CTC models on the same data. − Small data; 0.2-point margin. |
| Fidel: Surya OCR [1] | Line | Fidel: 40,855 handwritten lines (411) | Paper: yes. Public release: no, all test writers also in training | Existing OCR system, fine-tuned | Deskewing, binarization, line segmentation | None | 11.0 | 33.0 | + Large dataset with writer numbers. − Released test file shares writers with training; writers from one city. |
| Fidel: DocTR CRNN-VGG16 [1], [14] | Line | As above | As above | CRNN+CTC | As above | None | 14.9 | 42.3 | + Published CTC result on Fidel handwriting. − As above. |
| Fidel: CRNN-Att [1] | Line | As above | As above | Model labeled CRNN-Att in the benchmark | As above | None | 30.7 | 52.7 | − Weakest system in the benchmark. |
| This project | Line | Fidel handwritten lines; AHL-D 29K | Yes: Fidel re-split by writer; AHL-D 29K official splits | CRNN+CTC (primary); TrOCR as comparison if time allows | Designed in Chapter 4; normalization and augmentation tested | Character-level, confusion-based, confidence-gated | To be measured | To be measured | Within-dataset, cross-dataset and photographed-page evaluation. |

**Table 2.4:** Comparison of related recognition, correction and mobile OCR studies (compiled from [7], [8], [9], [11], [12], [13], [15], [16], [21], [22])

| Study or system | Language, script and input | Approach | Data | Preprocessing | Error correction | Evaluation and reported result | Strengths (+) and limitations (−) |
|---|---|---|---|---|---|---|---|
| TrOCR [13] | English, Latin; printed and handwritten lines | Pre-trained image Transformer encoder and text Transformer decoder | 684 M synthetic printed and 17.9 M synthetic handwritten lines; IAM | Resize to 384 × 384; augmentation | None | IAM CER 2.89% (large model) | + Strong with large pre-training. − Pre-training scale out of reach; weak CRNN baseline. |
| Old Nepali HTR [12] | Old Nepali, Devanagari; handwritten lines | TrOCR encoder with BERT-style decoder; three-stage training | 3,100 handwritten lines; synthetic and printed lines | Label normalization; 20 augmentations; no binarization | None | CER 0.096 to 0.056; 0.049 with larger encoder | + Isolates data-centric steps. − No CTC baseline; one seed; confidential test set. |
| Kolak and Resnik [16] | Igbo, Cebuano, Arabic, Spanish; printed OCR output | Character-level noisy channel with finite-state machines | About 2,000–4,500 words of aligned text per language | Not applicable (text input) | Character language model and error model; space edits | Igbo WER 35.44% to 7.11% | + Low-resource; fixes merges and splits. − Printed text; WER only. |
| Gezmu et al. [9] | Amharic (and English); typed text | Noisy channel: word trigram model and keyboard error model; run-on word splitting | CACO and HaBiT corpora; 252 Amharic misspellings | Homophone folding; transliteration; number replacement | Non-word detection and correction | Top-1 accuracy 52.0% (Aspell 33.7%) | + Context-based ranking; shows corpus effect. − Non-words only; typing error model; rare forms lost. |
| Shimelis [8] | Amharic; typed words | Morphological analyzer with 2,398 stems and 717 rules; Fidel-aware distance | Controlled test set of 1,724 words | Punctuation and digit removal; homophone normalization | Non-word detection; grammatical candidate synthesis | Error recall 89%; intended correction suggested for 70% | + Handles inflection; script-aware distance. − Closed test set; no context; no baseline. |
| Kebede [7] | Amharic; printed lines | CNN-BiLSTM recognizer (not CTC); confidence gating; SymSpell or constrained LLM; confusion-matrix re-ranking | Printed ADOCR lines; 96,191-word dictionary | Grayscale; resize to 48 × 128 | Hybrid visual and linguistic re-ranking | Constrained LLM with re-ranking. Clean: CER 2.54% → 1.47%, WER 10.16% → 6.53%. Noisy: CER 8.50% → 4.94%, WER 27.60% → 19.09% | + Visual evidence constrains the LLM; no test leakage. − Printed text; one noise type; online LLM. |
| Guan and Greene [15] | Eight languages including Telugu; printed text | ByT5, mT5, mBART and others trained on synthetic errors | Clean corpora of 3 to 28 million characters | Rendered and degraded text images | Neural sequence-to-sequence; four error-generation methods | Telugu CER 34.12% to 25.28% | + Compares error generation. − Synthetic printed tests; 25.37% of Irish sentences worse. |
| ScanNote [21] | English; photographed printed and handwritten text | Android app using Huawei ML Kit OCR service | Not described | Handled by the vendor service | User editing | Handwriting accuracy 84.1% (undefined) | + Full capture, edit and export flow. − Accuracy undefined; vendor engine. |
| DocGuard [22] | English and Turkish, Latin; photographed documents | Flutter app; ML Kit on the device with rule-based date scoring | 500 document images | Handled by ML Kit; OCR lines joined into one text stream | Rule-based scoring; manual entry when uncertain | Exact match 94.0% (structured documents) | + On-device; privacy; user fallback. − Latin only; date extraction task. |
| DA-ECCO [11] | Not stated; photographed printed reports and meters | Edge–cloud hybrid OCR with difficulty-aware scheduling | 6,240 field images | Perspective correction; image quality scoring | Rule checks on formats, units and ranges | Exact match 94.1%; 238 ms median latency | + Real field images; latency and upload measured. − Printed only; private data. |


## 2.9 Summary and Identified Research and Development Gap

The reviewed literature establishes the components of the proposed system. Segmentation-free recognition with CTC or with Transformer encoder–decoders is the standard approach [5], [6], [13]. Data choices such as augmentation and staged training affect results as much as the architecture [4], [12]. Amharic spelling correction has been studied with statistical and morphological methods [8], [9], and Amharic OCR post-processing has been studied on printed text, where visual confusion statistics and confidence gating made language-model correction reliable [7]. Mobile OCR pipelines with a review step are well established [11], [21], [22]. Against this background, four gaps remain. Each is linked below to the specific objectives of the approved proposal that respond to it, numbered SO1 to SO11 in the order in which the proposal lists them (Chapter 1).

1. **No controlled comparison of recognition models on handwritten Amharic lines.** Among the studies reviewed, CTC and Transformer models have not been compared under the same data, split and budget on writer-disjoint Amharic data. Existing comparisons are on Latin script [6], [13], have no CTC model [12], or rely on small data with an unclear split and a margin of 0.2 points [10]. This gap is addressed by SO5 (design and implement the CRNN+CTC model, with TrOCR as a comparison if time and computing resources allow) and SO6 (train and evaluate the models with CER and WER).
2. **Weak and incomparable evaluation in Ethiopic studies.** Reported results differ in recognition unit, data size and writer separation, so they cannot be ranked [1], [4], [10]. None of the studies reviewed tests a model on a second dataset or on phone photographs, the released Fidel test file is not writer-disjoint (Section 2.5.2), and the two large line-level datasets cover different characters (Table 2.2). This gap is addressed by SO4 (prepare the Fidel and AHL-D 29K datasets), SO6 (evaluation within each dataset and across the two datasets) and SO10 (system-level testing, including photographs taken with the application).
3. **Correction of handwritten Amharic recognition output.** Amharic spelling correction targets typing errors [8], [9], and Amharic OCR post-processing has been evaluated on printed text only [7]. Among the studies reviewed, none corrects the output of a handwritten Amharic recognizer, where errors are more frequent and differ in kind, and several show that correction can damage correct text [15], [17], [18]. This gap is addressed by SO7 (analyze recognition errors and design the NLP-based correction module).
4. **No usable tool for handwritten Amharic.** Existing tools read printed Amharic, but none of the tools the group tested produced usable text from handwritten Amharic, and the mobile OCR systems reviewed depend on engines that do not support the Ethiopic script [3], [21], [22]. This gap is addressed by SO2 and SO3 (requirements and design), SO8 and SO9 (front end and integration), and SO10 (testing against the requirements).

These gaps are likely to matter to the beneficiaries named in the problem statement. Students and educators, researchers, offices, archives and general users who need to digitize handwritten Amharic have no tool that reads it, and the published accuracy figures do not show how a system would perform on their own handwriting. A correction step that changes correct words without the user noticing would add proofreading work instead of saving it. The stakeholder interviews planned in Chapter 3 will test these needs directly.

The project responds by combining handwritten Amharic recognition, NLP-based correction and a mobile application, and the reviewed evidence shaped each part of the design:

- **Recognition model and baseline.** CRNN+CTC is the primary model because it is compact [6], it has been applied to Amharic [4], and the evidence does not show a Transformer advantage under fair conditions [10], [13]. TrOCR is kept as a comparison if time and computing resources allow, as the approved proposal states. The baseline is a previously published system evaluated under the same conditions as the proposed model: the DocTR CRNN-VGG16 model from the Fidel benchmark [1], retrained and tested on the project’s own data splits.
- **Data and evaluation.** The Fidel handwritten data [1] and AHL-D 29K [20] are used for within-dataset and cross-dataset evaluation. Fidel is re-split by writer because its released test file shares writers with training, while the official AHL-D 29K splits are already writer-disjoint (Sections 2.5.2 and 2.5.3). Results are reported on handwritten lines only, with documented normalization, and the coverage differences in Table 2.2 are taken into account when building the output vocabulary.
- **Correction module.** Merged and split words are a main error type in line-level Amharic recognition (Section 2.4.2) and cannot be fixed word by word [16], [17]. Typing-error models do not describe visual confusions [8], [9], and unconstrained language models produce fluent but wrong corrections [7]. The module therefore works at character level, models space errors [16], derives its error model from the recognizer’s own confusions [7], [15], and passes confident words through unchanged [7]. Variant characters are preserved in the output (Section 2.4.3). It is evaluated by CER and WER before and after correction, by detection and correction separately, and by the proportion of correct words it preserves [8], [18].
- **Application design.** Because the on-device engines reviewed cannot read the Ethiopic script [3], the application relies on the project’s own recognition model. The reviewed systems show that running recognition on the phone, on a server or in a hybrid scheme trades accuracy against response time, data upload and privacy [11], [22]. The approved proposal places recognition on a remote server, and Chapter 4 weighs this choice against these trade-offs and specifies how the application behaves without a connection. The application keeps a review step in which the user corrects the text before saving or export [21], [22], and the image-quality check and data-retention questions raised by the mobile studies [11], [22] are also addressed in Chapter 4.

## References

[1] T. T. Chamisso, B. Guda, B. R. Adego, C. P. Sagbo, G. Z. Ashungafac, and A. Gueye, “Fidel: A large-scale sentence level Amharic OCR dataset,” *Int. J. Doc. Anal. Recognit.*, vol. 29, pp. 815–833, 2026, doi: 10.1007/s10032-026-00593-7.

[2] T. T. H. Nguyen, A. Jatowt, M. Coustaty, and A. Doucet, “Survey of post-OCR processing approaches,” *ACM Comput. Surv.*, vol. 54, no. 6, Art. no. 124, pp. 1–37, 2021, doi: 10.1145/3453476.

[3] Google, “Text recognition v2,” ML Kit, Google for Developers. [Online]. Available: https://developers.google.com/ml-kit/vision/text-recognition/v2 (accessed Dec. 10, 2026).

[4] F. Abdurahman, E. Sisay, and K. A. Fante, “AHWR-Net: Offline handwritten Amharic word recognition using convolutional recurrent neural network,” *SN Appl. Sci.*, vol. 3, no. 8, Art. no. 760, 2021, doi: 10.1007/s42452-021-04742-x.

[5] A. Graves, S. Fernández, F. Gomez, and J. Schmidhuber, “Connectionist temporal classification: Labelling unsegmented sequence data with recurrent neural networks,” in *Proc. 23rd Int. Conf. Mach. Learn. (ICML)*, Pittsburgh, PA, USA, 2006, pp. 369–376.

[6] B. Shi, X. Bai, and C. Yao, “An end-to-end trainable neural network for image-based sequence recognition and its application to scene text recognition,” *IEEE Trans. Pattern Anal. Mach. Intell.*, vol. 39, no. 11, pp. 2298–2304, Nov. 2017, doi: 10.1109/TPAMI.2016.2646371.

[7] B. Kebede, “Enhancing Amharic OCR with deep learning visual model and natural language post-processing,” thesis, Addis Ababa Univ., Addis Ababa, Ethiopia, 2026. [Online]. Available: https://etd.aau.edu.et/items/f354db24-1e68-4441-9110-d4cacb7df27c

[8] M. Shimelis, “Amharic spelling error detection and correction system: Morphology-based approach,” M.S. thesis, School of Inf. Sci., Addis Ababa Univ., Addis Ababa, Ethiopia, 2020. [Online]. Available: https://etd.aau.edu.et/items/c3fa4c12-e17d-48d6-93e5-ee276be39431

[9] A. M. Gezmu, A. Nürnberger, and B. E. Seyoum, “Portable spelling corrector for a less-resourced language: Amharic,” in *Proc. 11th Int. Conf. Lang. Resour. Eval. (LREC 2018)*, Miyazaki, Japan, May 2018, pp. 4127–4132.

[10] D. A. Tadesse, C.-M. Liu, and V.-D. Ta, “Gated convolution and stacked self-attention encoder–decoder-based model for offline handwritten Ethiopic text recognition,” *Information*, vol. 14, no. 12, Art. no. 654, 2023, doi: 10.3390/info14120654.

[11] Y. Wang *et al.*, “Difficulty-aware edge-cloud collaborative OCR for low-latency grid mobile image recognition,” in *Proc. SPIE, 6th Int. Conf. Adv. Algorithms Signal Image Process. (AASIP 2026)*, Guiyang, China, vol. 14370, 2026, Art. no. 143700Q, doi: 10.1117/12.3130478.

[12] A. Sarawgi, E. Garces Arias, and C. Zotter, “Digitizing Nepal’s written heritage: A comprehensive HTR pipeline for Old Nepali manuscripts,” in *Proc. 64th Annu. Meeting Assoc. Comput. Linguistics (Vol. 1: Long Papers)*, San Diego, CA, USA, Jul. 2026, pp. 14720–14746.

[13] M. Li *et al.*, “TrOCR: Transformer-based optical character recognition with pre-trained models,” in *Proc. AAAI Conf. Artif. Intell.*, Washington, DC, USA, vol. 37, 2023, pp. 13094–13102.

[14] Mindee, “Source code for doctr.models.recognition.crnn.pytorch,” docTR documentation, 2021–2025. [Online]. Available: https://mindee.github.io/doctr/v0.1.0/_modules/doctr/models/recognition/crnn/pytorch.html (accessed Dec. 13, 2026).

[15] S. Guan and D. Greene, “Advancing post-OCR correction: A comparative study of synthetic data,” in *Findings Assoc. Comput. Linguistics: ACL 2024*, Bangkok, Thailand, 2024, pp. 6036–6047, doi: 10.18653/v1/2024.findings-acl.361.

[16] O. Kolak and P. Resnik, “OCR post-processing for low density languages,” in *Proc. Human Lang. Technol. Conf. Conf. Empirical Methods Natural Lang. Process. (HLT/EMNLP)*, Vancouver, BC, Canada, 2005, pp. 867–874, doi: 10.3115/1220575.1220684.

[17] S. Drobac, P. Kauppinen, and K. Lindén, “OCR and post-correction of historical Finnish texts,” in *Proc. 21st Nordic Conf. Comput. Linguistics (NoDaLiDa)*, Gothenburg, Sweden, 2017, pp. 70–76.

[18] Q. Duong, M. Hämäläinen, and S. Hengchen, “An unsupervised method for OCR post-correction and spelling normalisation for Finnish,” in *Proc. 23rd Nordic Conf. Comput. Linguistics (NoDaLiDa)*, Reykjavik, Iceland, 2021, pp. 240–248.

[19] T. T. Chamisso, B. Guda, B. R. Adego, C. P. Sagbo, G. Z. Ashungafac, and A. Gueye, “Fidel: A large-scale sentence level Amharic OCR dataset (upanzi/fidel-dataset),” Hugging Face, 2025. [Online]. Available: https://huggingface.co/datasets/upanzi/fidel-dataset (accessed Dec. 10, 2026).

[20] M. K. Zewde, “AHLD-29k: A line-level Amharic handwritten text dataset (misiker/AHLD-29k),” Hugging Face, 2026. [Online]. Available: https://huggingface.co/datasets/misiker/AHLD-29k (accessed Dec. 10, 2026).

[21] W. S. Hoh, N. S. I. Mohamad Azizi, B. L. Ong, S.-K. Yoon, and Q. Ma, “ScanNote: A mobile application for enhanced text recognition and digital note-taking using machine learning-driven optical character recognition (OCR),” *J. Adv. Res. Des.*, vol. 124, no. 1, pp. 77–89, 2025, doi: 10.37934/ard.124.1.7789.

[22] M. Tat and B. Takgil, “Automated expiration date extraction from official documents: A real-time OCR-based mobile system,” *GU J. Sci., Part A*, vol. 13, no. 3, pp. 1200–1223, 2026, doi: 10.54287/gujsa.1964635.

## Appendix: Test of Existing OCR Tools on Amharic Samples

This appendix gives the samples, reference text, settings and outputs of the tool test described in Section 2.7.1. The test was carried out by Maryamawit Lemma on 23 November 2026.

### A.1 Samples and Reference Text

Two photographs were taken with a Samsung SM-M156B phone. The printed sample is a page of the Constitution of the Federal Democratic Republic of Ethiopia containing the heading and paragraph of Article 4 (Figure A.1). The handwritten sample is the same text copied by hand with a pen on ruled paper (Figure A.2). Both photographs were taken sideways and rotated upright before upload, and the same two files were given to every tool.

![Figure A.1: Printed sample: Article 4 of the Constitution of the Federal Democratic Republic of Ethiopia](appendix-figures/printed_page.jpg)

**Figure A.1:** Printed sample: Article 4 of the Constitution of the Federal Democratic Republic of Ethiopia

![Figure A.2: Handwritten sample: the same text copied by hand on ruled paper](appendix-figures/handwritten_copy.jpg)

**Figure A.2:** Handwritten sample: the same text copied by hand on ruled paper

The following text was typed from the printed page and used as the reference for both samples:

```
አንቀጽ ፬
የኢትዮጵያ ብሔራዊ መዝሙር
የኢትዮጵያ ብሔራዊ መዝሙር የሕገ መንግሥቱን ዓላማዎችና የኢትዮጵያ ሕዝቦች በዴሞክራሲ ሥርዓት አብረው ለመኖር ያላቸውን እምነት፣ እንዲሁም የወደፊት የጋራ ዕድላቸውን የሚያንጸባርቅ ሆኖ በሕግ ይወሰናል።
```

### A.2 Tools, Settings and Results

Four tools were tested: the mobile app Ethio OCR: Scan & Translate (version 1.1.5); Google Lens; Google Drive, by opening each image with Google Docs; and the OCR.space API with OCR Engine 3 and the language set to automatic detection. Each output was compared with the reference text and rated with one of four labels: readable (a few edits needed), partly readable (many edits needed), unusable (output unrelated to the text) and no output (no text could be selected). Table A.1 summarizes the results.

**Table A.1:** Results of the tool test on the printed and handwritten samples

| Tool | Version or setting | Printed sample | Handwritten sample | Internet needed |
|---|---|---|---|---|
| Ethio OCR: Scan & Translate | Version 1.1.5 | Readable, with some recognition errors | Unusable | No |
| Google Lens | — | Readable; text could be selected and copied | No output | Yes |
| Google Drive | Open with Google Docs | Readable; close match to the reference | Unusable | Yes |
| OCR.space API | OCR Engine 3; language automatic | Unusable; unrelated Amharic text | Partly readable; only the beginning matched | Yes |

### A.3 Outputs

**Google Drive, printed sample.** The text extracted by Google Docs was:

```
TIA:: ፡፡ ዝርዝሩን
በየራሳቸው ምክር ቤት ይወስናሉ፡፡
አንቀጽ ፬
የኢትዮጵያ ብሔራዊ መዝሙር
የኢትዮጵያ ብሔራዊ መዝሙር የሕገ
መንግሥቱን
ዓላማዎችና የኢትዮጵያ ሕዝቦች
በዴሞክራሲ
ሥርዓት አብረው ለመኖር ያላቸውን
እምነት
እንዲሁም የወደፊት የጋራ ዕድላቸውን
የሚያን ጸባርቅ ሆኖ በሕግ ይወሰናል፡፡
7
```

The first two lines come from the end of the preceding article, which is visible at the top of the photograph. Apart from line breaks, the output differs from the reference text in three places: the comma after እምነት is missing, የሚያንጸባርቅ is split into two words, and the full stop ። is returned as two word separators (፡፡).

**Google Drive, handwritten sample.** The text extracted by Google Docs was:

```
узфдо
PRAPAS TINOL
Paypas плюйся понос руда
возамин з да79079
издочу і ззян до розявон
рои оятса-з ра233 дохор
PS Ponsol
```

The output contains no Amharic characters.

**OCR.space, printed sample.** Figure A.3 shows the request settings and the text returned by the API (the ParsedText field of the response, wrapped to fit the page). Only the heading አንቀጽ ፬ and the page number 7 match the page; the rest is unrelated Amharic text.

![Figure A.3: OCR.space request settings and returned text for the printed sample](appendix-figures/fig_ocrspace_printed.png)

**Figure A.3:** OCR.space request settings and returned text for the printed sample

**OCR.space, handwritten sample.** Figure A.4 shows the request settings and returned text. The heading አንቀጽ ፬ and the words የኢትዮጵያ ብሔራዊ match the handwritten copy; the rest is unrelated Amharic text.

![Figure A.4: OCR.space request settings and returned text for the handwritten sample](appendix-figures/fig_ocrspace_handwritten.png)

**Figure A.4:** OCR.space request settings and returned text for the handwritten sample
