# CHAPTER 3: METHODOLOGY

## 3.1 Introduction

This chapter explains how the project will reach its objectives and why each method is chosen. The work has two parts that need different methods. The mobile application, the backend service and the database are software, and they are built with a software development method. The recognition and correction models are research components, and they are studied with controlled experiments: every model is measured against a baseline, on data splits that stay fixed. Sections 3.2 to 3.10 cover the development approach, requirements gathering, data, recognition, correction, the application, evaluation, tools and the work plan.

The main model is a convolutional recurrent neural network trained with connectionist temporal classification, called CRNN+CTC. A Transformer-based model, TrOCR, is trained on the same data for comparison, and the CRNN-VGG16 model of docTR is the baseline \[14\]. Accuracy is reported as character error rate (CER) and word error rate (WER). The data are two handwritten line datasets, Fidel and AHL-D 29K. The requirements and the detailed design are written in Chapter 4.

## 3.2 Overall Project Development Approach

### 3.2.1 Agile Software Development Methodology

The system is developed with an Agile approach, as stated in the approved proposal. The group uses a Scrum-based process adapted to a team of four: sprints of two weeks, a planning meeting at the start, a short weekly check, and a review with the advisor and a retrospective at the end. The backlog is kept as GitHub Issues on a project board, and every item names the requirement or objective it serves and its owner. A task is done when another member has reviewed its pull request, its unit tests pass and its requirement is linked. The risk register (Section 3.10.4) is reviewed at every sprint planning.

Three alternatives were considered. Waterfall finishes each phase before the next begins. It does not suit this project, because at the start the group knows neither the users’ requirements nor the accuracy the recognizer can reach. The Spiral model is built around repeated risk analysis. The project keeps the useful part, a risk register reviewed monthly with the advisor, but the full cycle is more planning than a four-member team working over two semesters needs. Prototyping alone helps to agree on screens, but it gives no structure for joining the backend, the database and the models. Agile lets the application, the recognizer and the correction module be built in parallel and joined as each becomes stable.

The model work inside the sprints follows the phases of the CRISP-DM process model \[23\] and an experimental method. Each experiment is a backlog item that asks one question and changes one factor, such as the model, the training data or the decoding method. The data splits and the metrics stay fixed, validation data is used for all tuning, each test set is used once, and the result is compared with a baseline. Negative results are reported as they are.

### 3.2.2 Development Iterations and Activities

An iteration lasts two weeks, which matches the interval between advisor meetings. It starts by choosing items from the backlog, a list of the work still to be done. It ends with a working increment or an experiment result, a short review and an update of the backlog. Each member’s work is recorded in the weekly logbook, and advisor meetings in the meeting minutes. Table 3.1 links each specific objective to its method, its measure of success and the section that describes it. The objectives are numbered as in the approved proposal. The design artifacts and requirements behind each objective are traced in Section 4.12.

**Table 3.1:** Method and success measure for each specific objective

| **SO** | **Objective (short)**                                       | **Method**                                                                     | **Success measure**                                                                                                                   | **Section**             |
|--------|-------------------------------------------------------------|--------------------------------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------------|-------------------------|
| SO1    | Review literature and existing systems                      | Thematic literature review; test of existing tools                             | Chapter 2 approved, with a comparison of related studies and a stated research gap                                                    | 3.3.3                   |
| SO2    | Gather and analyze requirements                             | Questionnaire survey, interviews, observation, review of existing applications | Requirements approved by the advisor; every requirement has an identifier such as FR-01 or NFR-01, a priority and a test case         | 3.3                     |
| SO3    | Design architecture, database and user interface            | Iterative design from the requirements                                         | Design review passed; every requirement linked to a design element                                                                    | 3.2.3, 3.7, 4.5 to 4.11 |
| SO4    | Prepare Fidel and AHL-D 29K                                 | Cleaning, coverage analysis, splits by writer, text-overlap check              | Fixed splits for both datasets; the writer overlap and text overlap of the Fidel test file stated                                     | 3.4                     |
| SO5    | Build CRNN+CTC, compare TrOCR                               | Experiment against a baseline                                                  | CRNN+CTC, the baseline and TrOCR trained on the same splits                                                                           | 3.5                     |
| SO6    | Train and evaluate within and across datasets               | Repeated runs; tests by writer; bootstrap intervals                            | Mean and spread of CER and WER over three seeds for every cell of Table 3.7; CRNN+CTC compared with the baseline by significance test | 3.5.5, 3.8              |
| SO7    | Analyze errors and design correction                        | Confusion analysis; confidence-gated, confusion-based correction               | Lower test CER and WER than without correction; share of correct words kept reported                                                  | 3.6, 3.8.4              |
| SO8    | Implement the mobile front end                              | Agile iterations in Flutter                                                    | Capture, review, correction, storage and export pass their test cases                                                                 | 3.7.1                   |
| SO9    | Integrate recognition, correction, application and database | Agreed API contract; integration tests                                         | An image goes from capture to a stored, exportable document                                                                           | 3.2.3, 3.7.4            |
| SO10   | Test and evaluate against requirements                      | Unit, integration, system, acceptance and usability testing                    | All high-priority test cases pass; 70% line coverage; 80% task completion; mean SUS of 68 or more                                     | 3.8.5 to 3.8.7          |
| SO11   | Document and demonstrate                                    | Version-controlled documentation; reproducibility package                      | Report and reproducibility package submitted; live demonstration given                                                                | 3.9, 3.10               |

The research questions and hypotheses of the study, and the method that answers each, are given in Table 3.2. Each is linked to the objectives in Table 3.1.

**Table 3.2:** Research questions, hypotheses and methods

| **Research question**                                                                | **Hypothesis**                                                                  | **Method and section**                                    |
|--------------------------------------------------------------------------------------|---------------------------------------------------------------------------------|-----------------------------------------------------------|
| RQ1. How accurately can handwritten Amharic lines be recognized within each dataset? | H1. CRNN+CTC has a lower CER than the docTR baseline.                           | Controlled comparison; Sections 3.5.5 and 3.8.1           |
| RQ2. How does accuracy change for unseen writers and across datasets?                | H2. CER is higher across datasets than within the training dataset.             | Unseen-writer and cross-dataset tests; Section 3.8.2      |
| RQ3. Can confidence-gated correction reduce errors without damaging correct words?   | H3. It lowers CER compared with no correction and with the word-list corrector. | Ablation on the same test lines; Sections 3.6.3 and 3.8.4 |
| RQ4. How much error does the page-to-line pipeline add on phone photographs?         | No hypothesis; descriptive.                                                     | Automatic against reference boxes; Section 3.7.4          |

### 3.2.3 Integration of the Recognition Model, Correction Module, and Mobile Application

The mobile application checks the quality of a photograph and sends it to the backend. The backend finds the page, divides it into lines (Section 3.7.4), runs the recognition model and then the correction module, deletes the photograph, and returns editable text with the uncertain words marked and corrections suggested. The user reviews the text, fixes remaining errors, and saves or exports it. The architecture diagram is in Section 4.6.

The application, the recognizer and the correction module are developed in parallel against a shared request and response format, called the API contract. The contract is written as an OpenAPI description generated by FastAPI. The first version is agreed at the design review. It is frozen when the recognizer interface is stable, and any change before or after that needs the agreement of both sides. The planned operations are summarized in Table 3.3 and specified in Table 4.20. Errors are returned with a code and a message, for example for an invalid file, a page without text lines or a server error.

Until the real models are ready, the application and the backend use a placeholder recognizer that returns fixed text. A component joins the integrated build when it is stable. For a software component this means its unit tests pass. For the recognizer it also means that its CER on validation data is within the limit of NFR‑02, for the correction module that it lowers the CER on validation data, and for both that the whole system still meets the response-time requirement NFR‑01 on the demonstration laptop. If a new component fails either condition, the last version that passed stays in the build.

**Table 3.3:** Planned API operations

| **Operation**                                                    | **Request**                                                 | **Response**                                                                                                            |
|------------------------------------------------------------------|-------------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------|
| POST /recognize                                                  | Image; also the line boundaries, if the user corrected them | Recognized lines with their boundaries; for each word, its text, whether it is uncertain, and its suggested corrections |
| POST /auth/register, /auth/login, /auth/refresh and /auth/logout | Email address and password, or renewal token                | Sign-in token, renewal token or confirmation                                                                            |
| POST /auth/forgot-password and /auth/reset-password              | Email address; then the emailed code and a new password     | Confirmation                                                                                                            |
| GET, PUT and DELETE /documents                                   | Sign-in token; the document                                 | The documents changed since the last backup, or confirmation                                                            |
| DELETE /account                                                  | Sign-in token                                               | Confirmation that the account and its documents are deleted                                                             |
| GET /health                                                      | None                                                        | Whether the service is running and the model is loaded                                                                  |

Accounts are optional, as the survey led the group to decide (Section 4.3.1). Recognition needs no account. Only a signed-in user’s documents are stored on the server, and each belongs to that user’s account. Export files are created on the phone, so the server has no export operation.

## 3.3 Requirements Gathering and Investigation Methods

This section gives the methods. The findings are reported in Section 4.3.1. The university guideline requires the ethical screening checklist (guideline Appendix M) and the written approval of the advisor and the Committee for projects with human participants. The questionnaire survey was opened with the advisor’s approval. Interviews, observation, the collection of handwritten pages and the usability test begin only after both approvals are in writing. All four members take part in the interviews and the observation.

The guideline places the requirements baseline in weeks 5 to 7 of the first semester. If the baseline is reached before the interviews are finished, it is built from the survey, the tool test, the literature and the group’s own knowledge, marked provisional, and revised after the interviews.

Participation in every activity is voluntary, only adults take part, nothing is audio-recorded, and names and contact details are not stored with the answers. No personal or confidential data is sent to an external AI service. The consent statements are in Appendix C and the survey questions in Appendix D.

### 3.3.1 Interviews

**Questionnaire survey.** An anonymous online questionnaire in Google Forms was opened on 16 December 2026. A questionnaire was chosen as the first step because it reaches people quickly and asks everyone the same questions, so the answers can be counted. Before the first question, respondents confirm that they are 18 or older and agree to take part. No names, email addresses or contact details are asked for. The questions cover how respondents work with handwritten Amharic today, the features they need, how long they would wait, what should happen to their photographs, and whether they would create an account.

The first version had 25 questions. After five responses it was shortened to 18, because it took too long to answer, so a few questions have only five answers. The questions of both versions are in Appendix D. The sample is small and not random, so the results show the needs of the people who answered and not proportions in the population. The interviews and the observation follow, to explain the answers and to reach the user groups that the survey has not reached.

**Interviews.** Semi-structured interviews are held with potential users from the groups named in the proposal: students and teachers, researchers, office staff who handle handwritten records, library and archive staff, and general users. A semi-structured form asks every participant the same core questions and still leaves room to follow up, which a fixed questionnaire alone does not.

Participants are people who regularly handle handwritten Amharic. They are recruited from the groups above through contacts of the members and by asking participants to name others. Sampling is purposive, by user group, with further contacts found through participants. The plan is at least 3 and at most 5 participants in each of the five groups, 15 to 25 in all. Within these limits, interviews in a group stop when new interviews bring no new needs. Every participant gives informed consent. Answers are written down under a participant code and nothing is audio-recorded. The interview guide is tried with two people outside the sample before it is used. The interview guide is Appendix B and the consent statements are Appendix C.

### 3.3.2 Observation

With permission, members observe how people now copy, type and store handwritten Amharic: the steps they follow, the devices they use, the time it takes, how mistakes are found and fixed, and where the result is kept. Members do not photograph documents or copy personal content.

### 3.3.3 Analysis of Existing Applications

On 23 November 2026 the group tested four tools on one printed Amharic page and on a handwritten copy of it. The tools were Ethio OCR: Scan & Translate, Google Lens, Google Drive OCR and the OCR.space API. Three of them produced readable text from the printed page. None produced usable text from the handwriting. The samples and outputs are given in Section 2.7.1 and Appendix A. With one writer and one phone, this indicates the problem but does not measure it.

To measure it, the same tools will be run on 50 lines drawn at random, with a fixed seed, from the test set of each dataset (100 lines in all). Images are submitted by hand in Ethio OCR, Google Lens and Google Drive, and to OCR.space through its API within its free limits. Each output is scored with CER. A line is called usable if its CER is at most 0.10, that is, at most one character edit for every ten reference characters.

Each image is submitted once, in the listed order, and the date, application version and a screenshot of the output are saved. A refusal or empty output counts as CER 1.0 and is reported. A second member re-checks ten randomly chosen lines of each tool against the screenshots. Only public dataset images are used, and the terms of use of each service are read first. A service whose terms do not allow this use is left out, and the reason is reported.

The review of mobile OCR systems in Chapter 2 also found two useful features. One is letting the user review and edit the result, or enter it, before saving \[21\], \[22\]. The other is asking for a new photograph when the image quality is poor \[11\].

### 3.3.4 Analysis of Requirements Gathering Results

Survey answers are counted for each option and reported as numbers of respondents, out of those who were shown the question. Interview answers and observation notes are analyzed with thematic analysis \[24\]: the notes are read, short codes are given to meaningful statements, and the codes are grouped into themes. Two members code the first interviews separately and compare their codes before the rest are coded.

Each need becomes either a testable functional requirement, numbered FR‑01, FR‑02 and so on, or a measurable non-functional requirement, numbered NFR‑01 and so on. Each requirement gets a priority using the MoSCoW scheme (must, should, could, will not), a source, and a link to a specific objective and a test case. Where respondents want different things, the design gives the user the choice, with the option most of them prefer as the default, as long as it does not weaken privacy. A need is a Must if many participants mention it or if the main path of the application cannot work without it. The advisor approves the requirements at the requirements baseline gate. Later changes are recorded with their reason and their effect.

## 3.4 Dataset Collection and Preparation

### 3.4.1 Dataset Sources and Acquisition

The project uses two public line-level datasets from Hugging Face: the handwritten subset of Fidel, named upanzi/fidel-dataset \[1\], \[19\], and AHL-D 29K, named misiker/AHLD-29k \[20\]. Both were accessed on December 10, 2026. Fidel’s handwritten and typed transcriptions are released under CC BY-NC-SA 4.0, and its original images under CC BY 4.0, although the metadata field shows MIT \[19\]. AHL-D 29K is released under CC BY-NC 4.0 \[20\]. Both licenses allow the academic, non-commercial use made here.

Whether the application and the trained models may be distributed will be checked against the license terms before the design review. Until then, neither is shared beyond the group, the advisor and the examiners. If distribution is not allowed, the project releases only its code, split files and training scripts, the application is shown on the demonstration laptop, and no trained weights or dataset images are published. The dataset revision used in each preparation run is recorded.

### 3.4.2 Dataset Description and Organization

Fidel provides 40,855 handwritten lines in two released files, one for training and one for testing. AHL-D 29K provides 29,947 lines, split into 23,911 training, 3,046 validation and 2,990 test lines \[20\]. From each dataset the project uses three fields: the line image, its transcription and the writer identifier. Table 3.5 gives the planned splits.

### 3.4.3 Character Class Identification and Coverage Analysis

The script ml/src/char_coverage.py counts every character in the published transcriptions and groups it as Ethiopic syllable, Ethiopic punctuation, Ethiopic numeral, Latin digit, space, byte-order mark or other symbol. It also reports which of the core syllables are present and counts the labialized forms. For Fidel, the counts cover the 34,820 handwritten lines with text in the released training file. They show two differences between the datasets. AHL-D 29K has 42 syllables that never occur in Fidel, and Fidel has no Ethiopic numerals. The counts are given in Table 2.2.

Because of this, the output vocabulary is not taken from either training set. It is a fixed list built from Unicode ranges: the Ethiopic block, the Ethiopic Supplement and Extended ranges, the printable ASCII characters and nine typographic marks. This gives 616 characters, which include some code points that Unicode has not assigned and that are never trained. Both models and both datasets use the same list.

The alternative is a vocabulary built from each training split. After training on Fidel, such a model could never output the 42 syllables that occur only in AHL-D 29K, so cross-dataset results would show the limits of the vocabulary and not of the model. A fixed list also learns nothing from the test data. The cost of the unused outputs is small, because only the final linear layer grows with the vocabulary.

A reference character outside the list is encoded as the unknown symbol and counts as an error. The unknown symbol differs from the CTC blank: the blank produces no text, while the unknown symbol is scored like any other output, including in beam search. A character that never occurs in the training data still has an output unit, but the model cannot be expected to recognize it. Cross-dataset results are therefore also reported on the lines whose characters all occur in the training data.

### 3.4.4 Data Cleaning and Preprocessing

The Fidel labels need cleaning. Of the 34,820 lines counted (Section 2.5.4), 468 contain a byte-order mark, 29,696 contain double spaces and 29,221 end with a line break. Labels are cleaned in the same way for both models:

> 1\. Unicode NFC normalization.
>
> 2\. Removal of zero-width characters, byte-order marks and soft hyphens.
>
> 3\. Replacement of every run of white space, including line breaks and double spaces, with a single space.

Lines that are empty, or longer than 256 characters after cleaning, are dropped, and the number dropped is recorded. Some Amharic letters share a sound: ሀ, ሐ and ኀ; ሰ and ሠ; አ and ዐ; ጸ and ፀ. These letters are not merged in training or in the main scores, so the output keeps what the writer wrote. A second CER, computed after merging these letters, shows how much of the error comes from them alone.

Each image goes through these steps:

> 1\. Conversion to grayscale.
>
> 2\. Inversion, if the mean gray level is below 110 (light writing on a dark background).
>
> 3\. Contrast stretching, with 1% of the pixels clipped at each end.
>
> 4\. Cropping to the ink with a margin of 8 pixels. A pixel counts as ink if it is darker than the median gray level minus 50, with this limit kept between 60 and 215.
>
> 5\. Resizing to a height of 128 pixels, keeping the shape, up to a width of 3,200 pixels. Wider lines are compressed.

These steps are done once and shared by both models, so a difference between the models cannot come from different cleaning. The CRNN then resizes the image to a height of 64 pixels, which gives a width of at most 1,600 pixels. Its width depends only on the image, and never on the reference text (Section 3.5.2). TrOCR places the image on a 128 × 1024 canvas and compresses lines that are too wide. If the installed library cannot use this input size, the standard 384 × 384 size is used \[13\]. This distorts long lines badly. In that case the TrOCR result is reported as a secondary result only and is not used to judge one architecture against the other.

Augmentation is applied to training images only, and in the same way for both models. It consists of slant, small rotation, change of width, thicker or thinner strokes, blur and contrast change, each with the probability and range of Table 3.4. Because the application receives phone photographs and the datasets are scans, it also includes perspective change, shadow gradients, JPEG compression and noise. In the reviewed studies, augmentation was the preprocessing step with the most consistent benefit, although it raised the error of one AHWR-Net model \[4\], \[12\].

**Table 3.4:** Augmentation settings (training images only)

| **Change**                      | **Range**            | **Probability** |
|---------------------------------|----------------------|-----------------|
| Slant (shear factor)            | −0.3 to 0.3          | 0.5             |
| Rotation                        | −1.5° to 1.5°        | 0.4             |
| Width scaling                   | 0.8 to 1.2           | 0.4             |
| Thicker strokes                 | 3 × 3 minimum filter | 0.15            |
| Thinner strokes                 | 3 × 3 maximum filter | 0.15            |
| Gaussian blur                   | Radius 0.3 to 1.0    | 0.25            |
| Contrast factor                 | 0.6 to 1.4           | 0.3             |
| Perspective (corner shift)      | Up to 5% of height   | 0.3             |
| Shadow gradient (darkening)     | Up to 40%            | 0.3             |
| JPEG compression (quality)      | 40 to 90             | 0.3             |
| Gaussian noise (σ, gray levels) | 2 to 10              | 0.3             |

### 3.4.5 Data Annotation and Label Preparation

The transcriptions were provided by the dataset authors. The Fidel writers copied given sentences, and the authors describe a quality check during alignment \[1\]. The AHL-D 29K dataset card does not describe annotation \[20\]. Neither dataset reports agreement between annotators. To estimate label noise, two members compare the labels with the images for a random sample of test lines from each dataset and report the share of mismatches. This audit is finished before any model is run on a test set, and the two members see only the images and labels. Lines that both judge to be clearly wrong are excluded, the list is saved with the split files, and the number is reported. After that the test labels are frozen. A label error noticed later, for example during error analysis, is reported but not changed.

The group will collect 24 handwritten pages, photographed with the application, to test the steps between a page and its lines and the whole system: 20 test pages, two from each of ten writers, and 4 practice pages from other writers. Ten writers give a range of slant, spacing and touching lines, and 20 pages give a few hundred lines. This happens only after ethical approval, and the writers give consent and write nothing personal. Each page is transcribed by one member and checked by another.

The practice pages are used to set the thresholds and segmentation parameters of Section 3.7.4; each is photographed several times, in good and in poor conditions. The test pages are used once. No page is used for training. The photographs and consent forms are kept as Section 4.11.3 describes and are deleted after the final defense.

### 3.4.6 Training, Validation, and Testing Dataset Preparation

AHL-D 29K uses its official splits. They contain 144, 18 and 18 writers, and no writer appears in two splits.

The two released Fidel files share their writers (Section 2.5.2), so they are not used as the split. The handwritten lines of both files are pooled and divided by writer into training, validation and test sets, with about 70%, 15% and 15% of the writers, the proportions described for the Fidel benchmark \[1\]. The released files contain 412 writer numbers (Section 2.5.2), one more than the 411 writers that the paper reports \[1\]. Each writer number is assigned by a fixed hash, so every member obtains the same split. Lines without a writer number are used for training only. Test writers are therefore never seen during training or tuning.

The Fidel writers copied given sentences, so the same sentence may occur in training and test lines. This could let a recognizer, or the character language model of the correction module, recall a sentence instead of reading it. The share of test lines whose transcription also occurs in training is therefore measured, and results are also reported on the lines without such overlap, which are the main figures if the overlap is large. Splits are fixed before any preprocessing step that learns from data. Validation data is used for early stopping and for all tuning. Each test set is used once, for the final figures.

**Table 3.5:** Planned training, validation and test splits

| **Split**            | **Writers**           | **Lines**                                                |
|----------------------|-----------------------|----------------------------------------------------------|
| Fidel training       | About 70% (about 288) | Lines of these writers and lines without a writer number |
| Fidel validation     | About 15% (about 62)  | All lines of these writers                               |
| Fidel test           | About 15% (about 62)  | All lines of these writers                               |
| AHL-D 29K training   | 144                   | 23,911                                                   |
| AHL-D 29K validation | 18                    | 3,046                                                    |
| AHL-D 29K test       | 18                    | 2,990                                                    |

## 3.5 Handwritten Text Recognition Model Development Approach

The task takes an image of one handwritten Amharic line and returns its Unicode text. Rules written by hand cannot cover the variation between writers, so the mapping is learned from labeled data \[1\], \[4\]. The recognition experiments are shared with the group’s technical report for the course CoSc4511, which compares CRNN+CTC with TrOCR. The shared experiments are declared to the advisor and at the similarity check.

### 3.5.1 Proposed CRNN Architecture

The primary model is a CRNN trained from scratch. Convolution layers extract features from the image. A bidirectional LSTM with two layers reads these features as a sequence, and a linear layer scores every vocabulary character and the CTC blank at each frame \[6\]. The network has seven convolution layers, each with batch normalization and ReLU. Each LSTM direction has 256 units. The output has 618 values: the 616 characters, one unknown symbol and the blank. The model has about 9.0 million parameters. The figure is in Section 4.8.1 and the layer table in Section 4.8.3.

Two alternatives were considered. The first is the attention-based model labeled CRNN-Att in the Fidel benchmark, which had the highest handwriting error rates of the three systems reported separately for handwriting there \[1\]. The second is a Transformer encoder and decoder, which has shown only a small advantage on Ethiopic handwriting, without repeated runs \[10\]. CRNN+CTC is compact and needs no character segmentation \[5\], \[6\], and it has already been applied to handwritten Amharic words \[4\].

### 3.5.2 Connectionist Temporal Classification (CTC)

CTC adds a blank symbol to the vocabulary. A path gives one symbol to every frame. It is turned into text by merging repeated symbols and then removing the blanks. Training minimizes the loss in Equation (3.1) \[5\]:

$\mathcal{L}(x,y) = - ln\ \sum_{\pi \in B^{- 1}(y)}^{}{\prod_{t = 1}^{T}{p(\pi_{t}|x)}}$ (3.1)

Here x is the line image, y its transcription, T the number of frames, π a path of length T, B the mapping from paths to text, and p the model’s probability that the path’s symbol is the output at frame t. A label can be produced only if there are enough frames, as in Equation (3.2):

$T \geq L + r$ (3.2)

Here L is the number of characters and r the number of adjacent repeated characters. The network gives one frame for every four pixels of width. The width of a CRNN image depends only on the image: it is resized to a height of 64 pixels, keeping its shape, up to a width of 1,600 pixels, which gives at most 400 frames. It is never chosen from the reference text, because a deployed system does not know that text and the test must see the same input as the application.

A training line with fewer frames than its label needs is left out of training; in validation and test such lines are kept and count as errors. Their number is reported. Before the input size is fixed, the lines with too few frames are counted in the training and validation splits of both datasets; if they exceed 1% of either, the maximum width is raised.

The main results use greedy decoding, which takes the best symbol at every frame. To measure the gain in accuracy and the extra time, it is compared with beam search of width 4. For the CRNN this is a prefix beam search without a language model. For TrOCR it is the standard beam search.

### 3.5.3 Proposed TrOCR Fine-Tuning Approach

The proposal includes TrOCR as a comparison if time and computing resources allow. The decision to run it is taken at the design review (week 13), with a budget of 3 GPU-hours per run and six runs. If compute runs out, TrOCR is reported on one dataset only. CRNN+CTC and the baseline are the minimum scope. The starting model is microsoft/trocr-small-handwritten, which is pre-trained and then fine-tuned on English handwriting \[13\]. Its model page states no license, so its terms of use are confirmed before any distribution. The group’s contribution has five parts:

> 1\. Replace the English subword tokenizer with the shared character vocabulary.
>
> 2\. Re-initialize the decoder’s embedding and output layers.
>
> 3\. Adapt the input size to line images.
>
> 4\. Fine-tune the model on the Amharic data.
>
> 5\. Evaluate it.

TrOCR stays a comparison because it is larger than a CTC model and slower to generate text \[13\].

### 3.5.4 Model Training Strategy and Parameter Selection

Training runs on the NVIDIA T4 GPU of the free Google Colab service, using Python, PyTorch and Hugging Face Transformers. Both models use the AdamW optimizer, a learning rate that warms up and then follows a cosine curve down to 5% of its peak, gradient clipping at a norm of 5, mixed precision and early stopping on validation CER. Each run has the same limit of 3 GPU-hours, and training resumes from saved checkpoints after a disconnection. Table 3.6 gives the settings.

The CRNN learning rate is the PyTorch default for AdamW, and the TrOCR encoder rate is the default of the Transformers trainer. The other values are the group’s choices for a single free GPU and were not searched systematically. The original CRNN work used a different optimizer \[6\], so its settings are not copied. The learning rate and batch size are checked in short pilot runs, using validation CER only.

The baseline uses the same optimizer, schedule, vocabulary, preprocessing and time limit as the CRNN, and its learning rate and batch size are checked with the same pilot candidates, because settings that suit one network may not suit another. A limit of 3 GPU-hours gives slower models fewer epochs. The comparison is therefore between complete training recipes under a fixed free-GPU budget, which is the condition this project works under, and not between the best each architecture can reach, and the epochs completed and the stopping reason are reported for every run.

**Table 3.6:** Training settings

| **Setting**                     | **CRNN+CTC**         | **docTR CRNN-VGG16** | **TrOCR**                                  |
|---------------------------------|----------------------|----------------------|--------------------------------------------|
| Learning rate                   | 0.001                | 0.001                | 0.00005 encoder, 0.0001 decoder            |
| Weight decay                    | 0.0001               | 0.0001               | 0.01                                       |
| Batch size                      | 32                   | 32                   | 16, accumulated to 32                      |
| Maximum epochs                  | 50                   | 50                   | 20                                         |
| Early stopping patience         | 6 epochs             | 6 epochs             | 4 epochs                                   |
| Warm-up steps                   | 500                  | 500                  | 1,000                                      |
| Validation data used each epoch | All validation lines | All validation lines | A fixed sample of 800 lines                |
| Time limit per run              | 3 GPU-hours          | 3 GPU-hours          | 3 GPU-hours                                |
| Dropout                         | 0.2                  | docTR default        | Pre-trained model default                  |
| Input size (height × width)     | 64 × up to 1,600     | 64 × up to 1,600     | 128 × 1,024, or 384 × 384 if not supported |

Each model is trained three times on each dataset, with random seeds 42, 123 and 456. The split does not change with the seed. The mean and standard deviation over the three runs are reported, and a difference between models that is smaller than the spread between seeds is not claimed as an improvement.

The free Colab tier has no guaranteed quota; if it runs out, runs continue on the free GPU notebooks of Kaggle. If both quotas are too small for the minimum scope, CRNN+CTC and the baseline are first completed with seed 42 on both datasets, further seeds are added as time allows, and the number of runs behind every figure is stated.

The settings, training time, stopping reason and library versions of every run are recorded, together with the seed, the dataset revision and the split files. Splits are saved as lists of line identifiers, dependencies are pinned in environment files, and a table links each reported result to the script that produces it.

The planned load is six CRNN+CTC runs, six baseline runs and six TrOCR runs, that is 18 runs and at most 54 GPU-hours. The minimum scope is 12 runs and 36 GPU-hours. Runs are shared among the four members and made in this order, each on both datasets: CRNN+CTC and the baseline with seeds 42, 123 and 456, then TrOCR with the same seeds. Repeated or failed runs add to these figures.
