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

### 3.5.5 Recognition Model Comparison Approach

The baseline is the CRNN-VGG16 model of docTR \[14\], a published system that was evaluated in the Fidel benchmark \[1\]. The group trains it from scratch on the same training splits as CRNN+CTC, and the figures reported in \[1\] are quoted only for context. The report states the conditions under which each model was trained.

Models are compared on the same test sets. Lines written by the same writer are not independent, so the unit of the statistical tests is the writer. Before one model is called better than another, the per-writer CER of the two, averaged over the seeds, is compared with the Wilcoxon signed-rank test \[25\]. A 95% confidence interval for the difference in CER is estimated by a bootstrap that draws writers with replacement, with 2,000 resamples \[26\]. The p-values of all model comparisons are adjusted with the Holm method \[27\], and the size of each difference is reported with its interval, because with many lines even a tiny difference can be significant. The test on per-line CER is reported only as a secondary result.

The AHL-D 29K test set has only 18 writers, so the per-writer test has limited power and may miss small real differences. A result that is not significant is therefore not read as showing that two models are equal. Averaging over seeds leaves training-seed variation out of the test, so the test CER of each seed is also reported, with the number of seeds for which each model is better. These counts are descriptive only, since all runs share the same test writers, and are not used as evidence of significance.

For each model the following are measured on the same GPU: number of parameters, file size, training time, peak memory, inference time per line and lines per second. The model used in the application is chosen on validation results and not on test results. Among models with similar validation error, the smaller and faster model is preferred.

## 3.6 NLP-Based Text Correction Methodology

### 3.6.1 Identification and Analysis of Recognition Errors

The chosen recognizer is run on validation data. Each output is aligned with its reference by edit distance, and substitutions, deletions and insertions are counted. A character confusion matrix is built. Substitutions are grouped into these types:

> 1\. Letters with the same sound.
>
> 2\. The right consonant with the wrong vowel order.
>
> 3\. The right vowel order with the wrong consonant.
>
> 4\. Both wrong.
>
> 5\. Spaces.
>
> 6\. Punctuation, digits and other symbols.

Merged and split words are counted separately \[1\], \[16\]. So are non-word errors and real-word errors \[2\], \[9\].

### 3.6.2 Amharic-Specific Language Patterns

The patterns that shape the method come from the literature and are checked against the project’s own errors. They are:

> • visually similar characters and wrong vowel orders \[1\], \[4\], \[10\];
>
> • merged and split words at line level \[1\];
>
> • letters with the same sound \[8\], \[9\];
>
> • rich morphology, which leaves many valid words outside any word list \[8\], \[9\];
>
> • Ethiopic punctuation such as ፡, ። and ፣.

### 3.6.3 Proposed Text Correction Approach

The module follows the conclusion of Chapter 2. It works on characters and treats the space as a character, so that merged and split words can be corrected \[16\]. Corrections are proposed only for uncertain words, and confident text passes through unchanged \[7\]. The score of a word is the lowest confidence among its characters, because one wrong character makes the word wrong, and the confidence of a space counts for the words on both sides of it. A word is uncertain if its score is below a threshold. Such conservative correction helps to protect correct words, although its gains may be small \[17\].

For an uncertain word, candidates are made by a small number of character and space edits, taken from the recognizer’s own confusions. Candidates are ranked with the noisy-channel score in Equation (3.3) \[2\], \[16\], and a candidate is proposed only if it beats the original by a margin. At most three are proposed for a word:

$\widehat{c} = \underset{c}{arg\ max}\ \lbrack log\ P(o|c) + \lambda\ log\ P(c)\rbrack$ (3.3)

Here o is the recognizer output and c a candidate correction. P(o \| c) is the probability, from the confusion statistics, that c is recognized as o. P(c) is the probability of c under a character n-gram language model, and λ is a weight. A lower λ makes the visual evidence count for more, which earlier work found necessary \[7\].

The language model is trained on training-split transcriptions only. Because the validation sets have few writers, they are not cut into fixed halves. The validation writers are divided by a fixed hash into five folds, and cross-fitting is used: the lines of each fold are corrected with confusion statistics taken from the other four folds, so no line is corrected with statistics that include it. Predictions on training data are not used, because there the recognizer makes fewer errors and the statistics would be too optimistic.

The settings of the module are tuned on the pooled held-out predictions of all five folds, by grid search for the lowest CER. Ties go to the setting that keeps more correct words. The values tried are:

> • confidence threshold: 0.5, 0.6, 0.7, 0.8, 0.9 and 0.95;
>
> • number of edits: one or two;
>
> • weight λ: 0.1, 0.25, 0.5, 1 and 2;
>
> • margin: 0, 0.5, 1 and 2;
>
> • order of the language model: 3 to 6, with add-k smoothing.

The training text consists largely of copied or collected sentences, so a character model may memorize phrases instead of learning general Amharic. Results are therefore also reported on test lines whose transcription does not occur in training, and weaker correction across datasets is expected to be possible. In cross-dataset tests the module uses the language model and confusions of the dataset on which the recognizer was trained.

The whole design relies on the recognizer’s confidence, and the probabilities of neural networks are often too high \[28\]. The calibration of the character confidence is therefore checked with a reliability diagram and the expected calibration error (ECE). The temperature for temperature scaling \[28\] is cross-fitted on the same folds, and scaling is applied if the ECE without it, over all validation lines, exceeds 0.05. For the test sets, the confusion statistics and the temperature are fitted once on all validation writers. Early stopping uses the same validation writers, so validation figures may be optimistic and are not reported as final results.

A word list may be added as further evidence. The candidate list is the Amharic list of the wikidict-wordlist project, which has 11,017 entries in the project’s copy, is released under CC0 and contains many proper nouns \[29\]. Because of Amharic morphology, a word missing from the list is not treated as wrong for that reason alone. Letters with the same sound are kept as written in the output; they are merged only in internal steps such as the word-list lookup. No external large language model service is used, for privacy and offline use. The module is compared on real recognizer output with a simple word-list and edit-distance corrector, and with versions of itself without the confidence gate, without the language model, without the confusion statistics and with the word list.

### 3.6.4 Integration of the Correction Module with the Recognition Model

The module runs on the server after decoding. It needs a confidence for each character, which the recognizer must output together with the text; this is added to the experiment code. For each word the module returns the original text, a mark if the word is uncertain, and up to three suggestions, best first. It never overwrites the recognized text. By default, the application highlights the uncertain words and the user picks a suggestion, keeps the word or edits it, because eight of nine survey respondents asked for this. A user who prefers it can switch on automatic correction in the settings; the application then applies the first suggestion, marks each change and lets the user undo it. Because the choice is made in the application, the server result is the same in both cases. The design is in Section 4.9.

## 3.7 Mobile Application Development Methodology

### 3.7.1 Mobile Application Development Approach

The application is written in Flutter, which builds Android and iOS versions from one code base. Native development would need two separate applications. React Native also shares code, but it draws the screen with each phone’s own components, while Flutter draws every element itself. The same Ethiopic font and layout therefore look the same on every phone. The approved proposal also specifies Flutter. The application is tested on Android phones and on at least one iPhone, because four of nine survey respondents use an iPhone.

The application has screens for capturing or uploading a page, adjusting the photograph, reviewing and editing the text, exporting, the saved documents, the settings and the optional account. Where the survey showed different needs, the user chooses: suggestions or automatic correction, the export format (Word, plain text or PDF), Amharic or English for the interface, whether to keep a photograph with its document on the phone, and whether to create an account. First versions of the capture, review and export screens exist in the repository. The screens are built step by step from the wireframes in Section 4.10, with a font that displays Ethiopic text.

### 3.7.2 Backend API Development

A FastAPI service written in Python hosts preprocessing, recognition and correction. FastAPI was chosen over Flask, which needs extra libraries for request validation and interface documentation. It was also chosen over Django, whose full web framework is more than a service of this size needs. Running the models in Python also avoids converting them for the phone. The models run on the server and not on the phone, because the on-device engine reviewed, Google ML Kit, does not support the Ethiopic script \[3\], because TrOCR is too large for a phone and because the correction module and the models change while the project runs. The cost is that images leave the phone, which the rules in Section 3.7.3 reduce; recognition on the phone is left as future work.

### 3.7.3 Database Management Approach

The system uses two databases. A SQLite database on the phone holds every saved document, the list of photographs that wait for a connection or are kept with a document, and the settings, so the application works without an account and without a connection. SQLite needs no server and is a single file inside the application. A PostgreSQL database on the server holds the accounts and a backup of the documents of users who sign in, so that they can open them on another phone. PostgreSQL is named in the proposal, suits these linked records and lets several users work at once; a document database would enforce the links less strongly. The tables, fields and backup rules are in Section 4.7.

The proposal planned to store uploaded images on the server. The design does not, and the change is recorded in the change log. The server deletes each photograph as soon as it has been processed, including when processing fails, and never writes it to a log. Seven of nine survey respondents wanted photographs to be kept for some time, so the user can choose to keep a photograph with its document, on the phone only. Before the first photograph is sent, the application explains this and asks the user to agree (Appendix C.3). Photographs of users are never used to train or tune a model.

An account is identified by an email address and a password, of which only a bcrypt hash is stored. Every document request is checked against the account, so one user cannot read the documents of another. A user who forgot the password receives a six-digit code by email and sets a new one. A user can delete any document or the whole account, which removes it from the server. The application presents its output as a draft and marks every uncertain word, because a wrong transcription of an official record can cause harm. The security design is in Section 4.11.

### 3.7.4 Model and Mobile Application Integration

The application calls the server over HTTPS. Images are sent as file uploads and results come back as JSON. The server accepts only valid JPEG and PNG images of at most 10 MB and 4,000 pixels on the longest side. Many phones take larger photographs, and an iPhone may save them in the HEIC format, so the application first converts each photograph to JPEG and reduces it to these limits.

Recognition needs a connection, as the proposal states among its limitations. Without a connection, the application keeps captured images waiting and sends them later, and the user can still read and edit documents already saved on the phone. The messages for failed requests are defined with the design in Chapter 4.

The demonstration runs on a group laptop with the models and the database installed, and a recorded demonstration is prepared as a backup. Afterwards the backend is moved to a free hosting service, so that people outside the group can try it, if the service has enough memory for the models.

**Page-to-line pipeline.** The datasets and the experiments use single scanned text lines, but the application receives a photograph of a whole page. The steps between the photograph and the recognizer are not covered by any dataset, and they decide whether the models can be used at all. They also address the risk that models trained on scans perform poorly on phone photographs (risk R7 in Table 3.12). The steps use classical image processing with the OpenCV library and need no labeled training data, which suits the data that exist. The first release reads one page per photograph, with horizontal handwriting in a single column, on plain or ruled paper. Tables, drawings, several columns and strongly tilted text are outside the scope and are stated as limitations.

**Capture quality check.** Before a photograph is sent, the application judges whether it can be read, so that a poor photograph is noticed even without a connection. It measures the sharpness (the variance of the Laplacian of the reduced grayscale image), the brightness (the mean intensity and the share of saturated pixels) and the resolution. If a measure is outside its threshold, the application says what is wrong and suggests a new photograph, as in \[11\]. The user can retake it or continue anyway. The thresholds are set on the practice pages (Section 3.4.5), so that the photographs that two members judge readable pass and those they judge unreadable are flagged.

**Page detection and deskewing.** The page is found as the largest four-sided outline in the edge image of the blurred photograph, and the image is straightened by a perspective transform. If no outline is found, the whole image is used; the user can also crop the image before sending it. Uneven light and shadows are reduced by dividing the image by a strongly blurred copy of itself, which estimates the background. The result stays a grayscale image, because the models were trained on grayscale lines; a black-and-white copy is used only to find the lines. The skew of the text is estimated by trying angles from −5° to 5° in steps of 0.5° and choosing the one for which the horizontal projection of the ink has the largest variance, and the image is rotated back by that angle.

**Line segmentation.** The method starts from the horizontal projection profile, which is the amount of ink in every pixel row: the valleys between its peaks mark the gaps between lines. It is simple and needs no training data, but a single profile for the whole page fails on handwriting, where lines slope, curve or touch. The page is therefore cut into vertical strips, 8 to start with, and the profile is computed for each strip. The gaps are then joined from strip to strip into separating paths that can follow a sloping or curved line. Where two lines touch, the path follows the route that crosses the least ink, so that it goes around letters instead of through them. Each line is cut out with a small margin and goes through the preprocessing of Section 3.4.4, so that it looks like the lines on which the models were trained. Table 4.18 gives the steps.

If the result is implausible, for example one very tall line or lines of very different heights, the application warns the user. The user can then correct the line boundaries by hand on the photograph, which is still on the phone, and send it again with the corrected boundaries, or keep the result as it is. This manual correction is the fallback when the automatic method fails.

A learned line detector would be more robust, but it needs labeled line boundaries, which neither dataset provides, so it is left as future work.

**Evaluation of the pipeline.** The pipeline is evaluated on the 20 test pages (Section 3.4.5), which are used once, and on the test lines of the datasets. The number of strips and the other parameters are fixed on the practice pages before this:

> 1\. Quality check: how often its decision agrees with the judgment of two members, shown as a confusion table.
>
> 2\. Line segmentation: the group draws reference boxes for the lines of each page. A detected line is correct if its overlap with a reference box, measured as intersection over union, is at least 0.5. Boxes are matched one to one. A line split into two boxes therefore gives at most one match and at least one false detection, and two merged lines give at most one match and at least one miss. Precision and recall of lines and the numbers of split and merged lines are reported.
>
> 3\. End-to-end accuracy: the CER of the pages recognized with the automatic segmentation and with the reference boxes. The line texts of a page are joined in reading order before scoring, so splits and merges also affect the CER. The difference shows how much of the error comes from the segmentation. These figures use no manual correction; results after the user corrects the boundaries are reported separately.
>
> 4\. Robustness: the phone-style degradations of the augmentation (perspective change, shadow gradients, JPEG compression and noise) are applied to the test lines of a dataset at three fixed strengths, and CER is reported against strength for CRNN+CTC and the baseline.

## 3.8 Evaluation and Testing Methodology

Recognition and correction are evaluated by experiments, and the system is evaluated by unit, integration, system and user-oriented tests. Unit, integration, system, acceptance, performance, usability and security testing are used. Load testing with many users is left out, because the first release is used only for the demonstration and small trials and is not offered as a public service.

A test plan is prepared during the design phase, and every test case, at every level, names the requirement it checks. Maryamawit tests the page-to-line pipeline and the backend, and Leawi tests the mobile application, so that no part is tested only by the member who built it.

An example of a measurable non-functional requirement is NFR‑01: for at least 95% of requests, the text of a one-page photograph reaches the phone within 60 seconds. This is an upper limit; the goal is 10 seconds, which eight of nine survey respondents would accept.

### 3.8.1 Recognition Model Evaluation Using CER and WER

CER and WER are defined in Equations (2.1) and (2.2) of Chapter 2. CER is computed over all characters of the test set, and spaces count as characters. WER takes words, meaning the parts separated by spaces, in place of characters. Labels are normalized as described under data cleaning, and edit distances are calculated with the RapidFuzz library. Four further figures are reported: the mean CER per line, the share of lines recognized with no error, the CER with same-sound letters merged, and the CER on lines whose characters all occur in the training data.

NFR‑02 is met if the CER of CRNN+CTC on the Fidel test set, averaged over the seeds, is at most 16.5%, the value that the group’s first model reached on validation data. Whether CRNN+CTC is better than the docTR baseline is a research question (H1 in Table 3.2) and not a requirement, because the answer is not known in advance.

### 3.8.2 Within-Dataset and Cross-Dataset Evaluation

Table 3.7 shows the experiments. Each model is tested on the test set of its own dataset and on that of the other one. All test writers are unseen in training.

**Table 3.7:** Within-dataset and cross-dataset experiments, for each model and seed

| **Trained on**         | **Tested on Fidel test set** | **Tested on AHL-D 29K test set** |
|------------------------|------------------------------|----------------------------------|
| Fidel training set     | Within-dataset               | Cross-dataset                    |
| AHL-D 29K training set | Cross-dataset                | Within-dataset                   |

### 3.8.3 Recognition Error Analysis

For each model, the following are examined: the confusion matrix, the substitution types listed for error analysis, and the CER by character class, line length and writer. Representative failures are shown with their images, references and outputs. Possible causes, such as similar shapes, rare characters or poor images, are discussed.

### 3.8.4 Evaluation of the NLP Correction Module

CER and WER are reported before and after correction, on the same test lines. For this comparison the first suggestion for every marked word is applied, as in the automatic setting. NFR‑03 is met if this lowers the CER.

Detection is scored separately from correction. For detection, a word is positive if it differs from the reference, and a word is flagged if it contains a character below the confidence threshold; the measures are precision, recall and F-measure of the flags. For correction, the measure is the share of flagged errors for which the intended word is produced. Also reported are the share of originally correct words that stay correct, the number of words fixed and the number damaged, and the share of lines that improve, stay the same or get worse \[15\], \[18\]. The effect of the confidence threshold is shown on validation data.

### 3.8.5 Unit Testing

Automated tests cover the core logic: text normalization, CTC decoding, the metrics, the correction steps and the backend services. The Python parts are tested with pytest and the Flutter widgets with flutter_test. The coverage goal is at least 70% of lines in the backend and correction code.

### 3.8.6 Integration Testing

Integration tests check the application, the API, the models and the database together. An image sent from the application must be recognized, corrected, stored, retrieved and exported. Failures such as an invalid file, a poor photograph, a lost connection, a server error and an email that cannot be sent are also tested. Backup is tested with two phones signed in to one account.

### 3.8.7 System and User-Oriented Testing

System and acceptance test cases follow the test case template of the university guideline. Each case records an identifier, the requirement it checks (FR or NFR number from Section 4.3), the input or precondition, the expected result, the actual result, the status and the evidence. The photographed pages described under data annotation test recognition under real conditions. Performance tests measure the time from upload to result against NFR‑01. Security tests follow the main threats to this system (Table 4.27), with the OWASP Top 10 as the reference. They check that:

> • all traffic uses HTTPS;
>
> • passwords appear in the database only as hashes;
>
> • a user signed in to one account cannot open or delete a document of another;
>
> • wrong file types, files over 10 MB and images over 4,000 pixels are rejected;
>
> • a used, expired or repeatedly mistyped password-reset code is refused;
>
> • SQL typed into the email field has no effect;
>
> • the 26th request in a minute from one address is refused;
>
> • no photograph remains on the server after a request;
>
> • the database cannot be reached from outside the server.

The repository is also searched for secrets, and the dependencies are checked for known vulnerabilities. All security tests are run on the group’s own system only.

Table 3.8 shows two cases in this template. NFR‑09 includes the rule that each account can read only its own documents. Both requirements are specified in Section 4.3.3, and the full set of cases is prepared with the test plan during design.

**Table 3.8:** Illustrative test cases

| **ID** | **Requirement** | **Input or precondition**                                                 | **Expected result**                                    | **Actual result** | **Status** | **Evidence**     |
|--------|-----------------|---------------------------------------------------------------------------|--------------------------------------------------------|-------------------|------------|------------------|
| TC-01  | NFR-01          | A readable photograph of a test page; server running on the local network | Text is returned within 60 seconds                     | —                 | Not run    | Timing log       |
| TC-02  | NFR-09          | Two signed-in users; the first has a backed-up document                   | The second user’s request for that document is refused | —                 | Not run    | API response log |

Representative adult users complete set tasks: capture, correct, save and export. Task success is recorded, and afterwards the users answer the System Usability Scale questionnaire \[30\]. The tasks are: (1) photograph a sample page and obtain its text; (2) correct three errors; (3) choose a suggestion for an uncertain word; (4) save and reopen the document; (5) export it.

Ten participants, two from each user group, take part. The targets are that at least 80% of tasks are completed without help and that the mean SUS score is at least 68. With ten participants these are design targets and not statistical proof, so the mean SUS score is reported with its 95% confidence interval. The test is meant to find the main usability problems, not for statistical generalization. Defects are logged, fixed where possible and tested again, and the defects that remain are reported.

## 3.9 Development Tools and Technologies

Table 3.9 lists the tools and the reason for each choice. Open-source tools are preferred. Google Colab, GitHub and Hugging Face are free hosted services. Versions shown as “or later” are minimum versions. The exact versions used are recorded in the project and environment files.

**Table 3.9:** Development tools and technologies

| **Tool and version**                                                 | **Purpose**                      | **Reason and alternative**                                                                                              |
|----------------------------------------------------------------------|----------------------------------|-------------------------------------------------------------------------------------------------------------------------|
| **Mobile application**                                               |                                  |                                                                                                                         |
| Flutter 3.47 or later; Dart 3.13 or later                            | Mobile application               | One code base, over two native applications or React Native                                                             |
| sqflite (SQLite)                                                     | Documents on the phone           | No server needed, over plain files that cannot be searched easily                                                       |
| docx_creator 1.4 or later                                            | Word and PDF export on the phone | Creates both formats without a connection, over separate packages; its PDF output is tested with an Ethiopic font first |
| flutter_test                                                         | Widget tests                     | Part of Flutter                                                                                                         |
| **Machine learning and deep learning**                               |                                  |                                                                                                                         |
| Python 3.10 or later; PyTorch 2.2 or later                           | Model training                   | PyTorch as in the proposal, over TensorFlow                                                                             |
| Transformers 4.40 or later; datasets 2.19 or later                   | TrOCR and data loading           | Gives pre-trained TrOCR weights                                                                                         |
| docTR 0.8 or later                                                   | Baseline                         | Published baseline on Fidel                                                                                             |
| OpenCV 4.9 or later                                                  | Page and line processing         | Classical methods need no labeled boundaries                                                                            |
| **NLP**                                                              |                                  |                                                                                                                         |
| RapidFuzz 3.0 or later                                               | Edit distance                    | Faster than a plain Python implementation                                                                               |
| Project character n-gram language model                              | Candidate ranking                | Local, over an online language model service                                                                            |
| **Backend and database**                                             |                                  |                                                                                                                         |
| FastAPI 0.111 or later; Uvicorn 0.29 or later; Pydantic 2.7 or later | Web service                      | Over Flask and Django                                                                                                   |
| PostgreSQL 15 or later                                               | Accounts and backed-up documents | Several users at once, over SQLite and a document database                                                              |
| bcrypt; JSON Web Tokens                                              | Passwords and sign-in            | Standard methods, over a method of the group’s own                                                                      |
| FastAPI-Mail                                                         | Password-reset emails            | Works inside the Python backend, over Nodemailer, which needs Node.js                                                   |
| pytest 8.2 or later; HTTPX 0.27 or later                             | Automated tests                  | Standard Python testing tools                                                                                           |
| **Version control and documentation**                                |                                  |                                                                                                                         |
| Git and GitHub (hosted service)                                      | Code, review and backlog         | Pull requests show each member’s work, over shared folders                                                              |
| UML diagram tool                                                     | Design diagrams                  | Standard notation, over informal drawings                                                                               |

### 3.9.1 Mobile Application Development Tools

The application is built for Android and iOS and tested on phones of both kinds. Building for iOS needs a Mac, which the group has. The application is developed with Flutter 3.47.7 and Dart 3.13.5, and every member should use this version.

### 3.9.2 Machine Learning and Deep Learning Tools

Training runs on Colab and the service runs on the demonstration laptop, so both environments record their library versions.

### 3.9.3 NLP Tools and Libraries

The language model and confusion statistics are stored as versioned files and loaded by the server, so correction works without an outside service.

### 3.9.4 Backend and Database Technologies

Settings, passwords and the email account’s password are read from environment variables and are not committed to the repository.

### 3.9.5 Version Control and Documentation Tools

Changes reach the main branch through reviewed pull requests, and each milestone is tagged.

## 3.10 Project Planning and Risk Management

### 3.10.1 Project Activities and Work Breakdown

Table 3.10 lists the work packages. Every member owns at least one major package, as the guideline requires. A lead coordinates a shared package and does not do all of its work. Shared packages have a named lead.

**Table 3.10:** Work packages, dependencies, owners and outputs

| **ID** | **Work package**                            | **Depends on**     | **Primary owner**                      | **Output**                       |
|--------|---------------------------------------------|--------------------|----------------------------------------|----------------------------------|
| WP1    | Literature review and requirements          | —                  | Maryamawit Lemma (lead), all           | Chapter 2, requirements baseline |
| WP2    | Data preparation and recognition models     | WP1                | Hallelujah Ezra                        | Splits, trained models, results  |
| WP3    | NLP correction module                       | WP2                | Eyob Nebyou                            | Module and evaluation            |
| WP4    | Architecture, database and interface design | WP1                | Eyob Nebyou (lead), all                | Chapter 4                        |
| WP5    | Mobile application                          | WP4                | Maryamawit Lemma                       | Application, quality check       |
| WP6    | Page-to-line pipeline                       | WP4                | Leawi Tadesse                          | Page and line processing         |
| WP7    | Backend, database and integration           | WP2, WP3, WP4, WP6 | Leawi Tadesse                          | Integrated system                |
| WP8    | Quality assurance and testing               | WP1, WP5, WP7      | Maryamawit Lemma (lead), Leawi Tadesse | Test plan and results            |
| WP9    | Documentation and demonstration             | All                | Hallelujah Ezra (lead), all            | Reports, presentation            |

### 3.10.2 Project Schedule

Figure 3.1 follows the two-semester timeline of the guideline and its gates: requirements baseline, design review, first defense, progress and prototype reviews, evaluation review and final defense. Below the guideline phases, each work package of Table 3.10 is placed in the phase in which its output is due, with its owner. The chart shows each gate as a diamond. The test plan is prepared during the design phase, the page-to-line pipeline (WP6) is built in the first eight weeks of the second semester, and the backend is first built with the placeholder recognizer and joined with the real models when they are stable. The chart replaces the month-level chart of the proposal.

<img src="figures/media/image2.png" style="width:5.9in;height:3.80573in" />

**Figure 3.1:** Project schedule by semester week

### 3.10.3 Resource Requirements

Table 3.11 lists the resources the project needs. No money is needed for them.

**Table 3.11:** Resources and who provides them

| **Resource**         | **Need**                                                                                                                                      | **Provided by**             |
|----------------------|-----------------------------------------------------------------------------------------------------------------------------------------------|-----------------------------|
| Computers and phones | Members’ laptops; Android phones for testing, including the Samsung SM-M156B used in the tool test; one iPhone, borrowed if no member has one | Group members               |
| Compute              | Google Colab T4 GPU (free tier, with session and usage limits) and Google Drive for checkpoints                                               | Google free services        |
| Data                 | Fidel and AHL-D 29K; optional word list; 24 photographed pages                                                                                | Public releases; volunteers |
| Software             | Open-source tools of Section 3.9                                                                                                              | Open source                 |
| Server               | A group laptop for the demonstration, then a free hosting service; an email account for password-reset codes                                  | Group members               |
| Budget               | No paid service is planned: the tools and compute of Section 3.9 are free                                                                     | Group members               |

### 3.10.4 Risk Identification and Mitigation

Table 3.12 summarizes the project risk register, which is reviewed with the advisor at least once a month. L, M and H mean low, medium and high. The status is Open or Closed; a closed risk stays in the table.

**Table 3.12:** Main project risks

| **ID** | **Risk**                                                             | **Prob.** | **Impact** | **Mitigation and fallback**                                                                                                                                               | **Owner**  | **Status** |
|--------|----------------------------------------------------------------------|-----------|------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------|------------|------------|
| R1     | A dataset becomes unavailable or its license does not allow the use  | M         | H          | Confirm access and licenses now; if one is lost, keep to the writer-disjoint split of the other                                                                           | Hallelujah | Open       |
| R2     | Not enough GPU time, or the free Colab quota is lost or reduced      | H         | M          | Fixed time limit and saved checkpoints; another free GPU service; runs in the order of Section 3.5.4; CRNN+CTC and the baseline are the minimum scope                     | Hallelujah | Open       |
| R3     | Scope grows too large                                                | H         | H          | Minimum scope is CRNN+CTC, correction and application; changes go through change control                                                                                  | All        | Open       |
| R4     | Schedule delay, including the parallel technical report              | H         | M          | Plan both schedules together; weekly logbook check                                                                                                                        | All        | Open       |
| R5     | Exposure of user images or participant data                          | M         | M          | Ethical approval first; anonymous answers; photographs deleted from the server after recognition; optional accounts; HTTPS; no personal data or secrets in the repository | Leawi      | Open       |
| R6     | Ethical approval is late or participants are hard to reach           | M         | H          | Submit the screening form early; provisional requirements from the survey, the tool test and the literature                                                               | Maryamawit | Open       |
| R7     | Models trained on scans perform poorly on phone photographs          | H         | H          | Phone-style augmentation, quality check, consented phone-photo test set; editable review                                                                                  | Hallelujah | Open       |
| R8     | Uneven contribution                                                  | M         | H          | Named owner for each work package; logbook records who did what                                                                                                           | All        | Open       |
| R9     | Automatic line segmentation fails on real pages                      | M         | H          | Restricted scope, quality check, manual correction of lines by the user                                                                                                   | Leawi      | Open       |
| R10    | Recognizer confidence is not reliable enough for the correction gate | M         | M          | Calibration check; compare with and without the gate                                                                                                                      | Eyob       | Open       |
| R11    | A member is unavailable for a long period                            | M         | H          | A second member reviews and can take over each package; work kept in the repository                                                                                       | All        | Open       |
