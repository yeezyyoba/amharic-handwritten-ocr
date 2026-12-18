# Chapter 4: Requirements Analysis and Design

## 4.1 Introduction

This chapter states what the system must do and how it is designed. It responds to two specific objectives of the approved proposal: SO2, to gather and analyze the requirements, and SO3, to design the architecture, the database and the user interface. It also gives the design of the recognition model and the correction module, whose development and evaluation methods are described in Chapter 3.

Section 4.2 describes the system, its boundary and the people involved. Section 4.3 states the requirements, which the advisor approves at the requirements baseline before the design is finalized. Sections 4.4 and 4.5 model how users work with the system and how it processes an image. Sections 4.6 to 4.11 give the architecture, the database, the recognition model, the correction module, the user interface, and security and privacy. Section 4.12 traces each objective and requirement to the part of the design that meets it.

## 4.2 System Overview and Scope

### 4.2.1 Overview of the Proposed Mobile Application

The proposed system is a mobile application, supported by a server, that turns a photograph of handwritten Amharic text into corrected, editable digital text. The user photographs a page with the phone camera or chooses an existing image from the phone's gallery. The application sends the image to the server. The server prepares the image, divides the page into lines, recognizes each line with the CRNN+CTC model and passes the text through the NLP correction module, which marks the words it is unsure about and proposes corrections. The server then deletes the image. The application shows the text with the marked words highlighted. For each one, the user picks a suggestion or keeps the word, fixes any remaining errors, and saves the document on the phone or exports it. An account is optional. Without one, saved documents stay only on the user's phone. A user who creates an account also has the saved documents backed up on the server, so they can be opened on another phone.

The system covers handwritten Amharic written in the Ethiopic script, in lines on a page. As the proposal sets out, it does not cover the layout analysis of complex documents, handwriting authentication, writer identification, or languages other than Amharic. Recognition runs on the server, so a new image can be recognized only with an internet connection; documents that are already saved remain available without one (Section 3.7.4).

### 4.2.2 System Boundary and External Interfaces

Figure 4.1 shows the system and the external entities it exchanges data with, as a context diagram in data-flow diagram notation: the whole system is one process, drawn as a circle; each external entity is a rectangle; each arrow is a flow of data. Everything inside the circle belongs to the system: the mobile application with its local storage of saved documents, the backend service with its database of accounts, the recognition model and the correction module. The datasets and the training of the models lie outside the running system. The models are trained separately, as described in Chapter 3, and are installed on the server as files.

![Figure 4.1: Context diagram of the system](figures/context.png)

**Figure 4.1:** Context diagram of the system

Table 4.1 lists the external interfaces. The connection between the application and the server is internal to the system and is specified with the architecture in Section 4.6.5.

**Table 4.1:** External interfaces of the system

| Interface | Direction | What passes and how |
| --- | --- | --- |
| User | Both ways | Touch input on the phone screen; text shown in a font that displays Ethiopic characters |
| Phone camera | Into the system | A photograph taken through the operating system's camera interface |
| Photo gallery | Into the system | An existing image chosen through the operating system's image picker |
| Phone storage and other apps | Out of the system | Exported files saved on the phone, and text shared to other apps through the operating system's share function; export formats Word (.docx), plain text (.txt) and PDF |
| Server host | Not a data flow | The machine that runs the backend: a team laptop during development and testing, then a free hosting service so that people outside the team can try the system |

### 4.2.3 System Stakeholders and Actors

Table 4.2 lists the stakeholders: everyone who uses the system, is affected by it or decides about it. The user groups are the beneficiaries named in the proposal.

**Table 4.2:** Stakeholders of the system

| Stakeholder | Interest in the system | Involvement |
| --- | --- | --- |
| Students and teachers | Turning handwritten notes and learning materials into editable text | Users; survey and usability tests |
| Researchers | Editable text from handwritten Amharic documents | Users; survey |
| Office and records staff | Digitizing handwritten records | Users; survey, interviews and observation |
| Library and archive staff | Preserving handwritten material in digital form | Users; survey, interviews and observation |
| General users | Converting their own handwritten notes | Users; survey |
| Project group | Building, testing and documenting the system | Developers |
| Advisor and Committee | A system that meets the objectives, the guideline and the ethical rules | Approve the requirements, the design and the ethical screening |
| Authors of Fidel and AHL-D 29K | Use of their data within the licence terms [19], [20] | Data providers |

An actor is a role that interacts with the system from outside. All user groups use the same functions, so they form one primary actor, the **User**. The differences between the groups, such as the documents they handle or how often they have an internet connection, appear as requirements and not as separate actors. The server, the recognition model and the correction module are parts of the system, so they are not actors. The system has no user accounts (Section 4.3.1), so there is no administrator actor. The actors and their use cases are described in Section 4.4.

## 4.3 Requirements Analysis

### 4.3.1 Requirements Gathering Results

**Analysis of existing applications.** The group's test of four tools on 23 November 2026 (Section 2.7.1 and its appendix) showed that printed Amharic is already served: three of the four tools gave readable text from a printed page. None gave usable text from the same paragraph written by hand. OCR.space matched only the beginning, and Google Drive returned characters from another script. Even the closest printed result differed from the page in punctuation and word spacing, so output has to be checked before use. Only Ethio OCR worked without an internet connection. These findings point to three needs: recognition built for handwriting, a review and edit step before the text is saved, and defined behaviour when there is no connection.

**Survey.** With the advisor's approval, the group ran an online questionnaire in Google Forms from 16 December 2026; the questions are given in [TEAM: appendix letter]. Taking part was voluntary and anonymous, and no names or contact details were collected. Nine people had responded by 18 December 2026. Five answered the first version of the questionnaire and four a shortened version, so questions asked in only one version have five or four answers. Table 4.3 summarizes the answers that bear on the requirements.

**Table 4.3:** Survey results and their effect on the requirements

| Topic | Answers (out of 9 unless stated) | Effect on the requirements |
| --- | --- | --- |
| Respondents | All 9 are university or college students aged 18 to 24 | Other user groups still to be covered |
| Phones | Android 5, iPhone 4 | Both platforms supported and tested (NFR-06) |
| Internet on the phone | Always 6, most of the time 3 | A connection is usually available (FR-15) |
| Need for digital text | Every week 4, every month 1, a few times a year 4 | Confirms the need |
| Documents handled | Class or lecture notes 5, old documents or archives 5, filled-in forms 3, records 2, personal notes 2 | Confirms the scope |
| Current practice | Type it themselves 4, keep only a photo or scan 3, use an app 2, someone else types it 1, do not digitize 1 | Confirms the problem |
| Existing tools | Never used one 6; printed text only 2; handwritten text 1. The two Google Drive users rated it 2 and 3 out of 5 | Agrees with the tool test |
| Features rated essential | Gallery upload 7, highlighting uncertain words 6, camera 5, search 5, several pages in one document 4, editing before saving 4 (important 5) | FR-02, FR-09, FR-13, FR-16 |
| Uncertain words | Suggest corrections and let me choose 8; correct automatically and mark the change 1 | FR-08, FR-09 |
| Export formats | Word 9, plain text 7, PDF 7, copy and paste only 2 | FR-14 |
| Waiting time per page | Up to 5 s 1, up to 10 s 5, up to 30 s 2, over a minute 1 | NFR-01 (30 s) |
| Wrong words accepted per page (5 answers) | 3 to 5 words 4, 1 to 2 words 1 | NFR-02 |
| No internet connection | Process on the phone 5, keep the photo and send later 3, always online 1 | FR-15; on-phone recognition recorded as future work |
| Photo on the server | Comfortable if deleted after processing 4, only for non-private documents 1 (5 answers); keep until I delete 4, 7 days 3, delete immediately 2 | FR-17, NFR-08 |
| Accounts | Prefer no account 4, only if optional 3, account is fine 2 | Optional account (FR-11, FR-19) |
| Interface language | Both, with a switch 9 | FR-18, NFR-05 |
| Likely to use the app (5 answers) | 4 out of 5: 3; 5 out of 5: 2 | Confirms the demand |

Figure 4.2 shows the answers to the six questions that led to design decisions.

![Figure 4.2: Survey answers behind the main design decisions (nine respondents)](figures/survey_bars.png)

**Figure 4.2:** Survey answers behind the main design decisions (nine respondents)

The survey settles four design decisions. First, eight of nine respondents want the system to suggest corrections and let them choose, so the correction module marks uncertain words and proposes corrections instead of changing the text itself. Second, five respondents would rather have recognition run on the phone without a connection. Running the models on the phone is outside the approved scope (constraint C3), so the system keeps the photograph and sends it when a connection returns, and on-phone recognition is recorded as future work. Third, four respondents prefer no account, three accept one only if it is optional, and two are fine with one. An optional account satisfies all nine: the whole system works without one, and users who create one get a backup of their documents and can open them on another phone. Fourth, four of the five who were asked would accept sending photos only if they are deleted after processing. Respondents who chose to keep photos still have them on their own phones, so the server deletes each image as soon as its result is returned.

All nine respondents are university students aged 18 to 24, so the results describe one user group. Teachers, office and records staff, and library and archive staff are not yet represented; the interviews and observation planned in Section 3.3 are meant to cover them [TEAM: add their results]. With nine respondents, the counts show preferences within this group, not proportions in the wider population.

### 4.3.2 Functional Requirements

Table 4.4 lists the functional requirements, in the specification form set out in Section 4.3.5. They are drawn from the approved proposal, the survey and the test of existing applications (Section 4.3.1), the constraints in Section 4.3.4 and the methods in Chapter 3. Where the survey supports a requirement, its source names the survey answer.

**Table 4.4:** Functional requirements

| ID | Requirement | Priority | Source | Objective |
| --- | --- | --- | --- | --- |
| FR-01 | The system shall let the user take a photograph of a handwritten page with the phone camera. | Must | Proposal; survey (essential 5, important 4) | SO8 |
| FR-02 | The system shall let the user choose an existing image from the phone's gallery. | Must | Proposal; survey (essential 7) | SO8 |
| FR-03 | The system shall let the user rotate and crop the image before it is recognized. | Should | Tool test; assumption A1 | SO8 |
| FR-04 | The system shall warn the user when a photograph is too dark, blurred or small to recognize, and offer to retake it. | Should | Assumption A1 | SO8 |
| FR-05 | The system shall send the image to the server and show that recognition is in progress until the result returns. | Must | Proposal; constraint C3 | SO9 |
| FR-06 | The system shall divide a page image into text lines before recognition. | Must | Constraint C1 | SO5, SO9 |
| FR-07 | The system shall recognize the handwritten Amharic text in each line and return the lines in reading order. | Must | Proposal | SO5 |
| FR-08 | The system shall check the recognized text with the NLP correction module, which marks the words it is unsure about and proposes corrections for each. | Must | Proposal; survey (suggestions 8) | SO7 |
| FR-09 | The system shall highlight each marked word and let the user pick one of its suggested corrections or keep the word as recognized. | Must | Survey (suggestions 8; highlighting essential 6) | SO7, SO8 |
| FR-10 | The system shall let the user edit the recognized text before saving it. | Must | Proposal; tool test; survey | SO8 |
| FR-11 | The system shall save the reviewed text on the phone as a document with a title and the date it was created, without requiring an account. | Must | Proposal; survey (no account 4, optional 3) | SO8 |
| FR-12 | The system shall list the saved documents and let the user open, rename and delete each one. | Should | Proposal | SO8 |
| FR-13 | The system shall let the user search the saved documents by words in their title or text. | Should | Survey (essential 5) | SO8 |
| FR-14 | The system shall export a document as a Word (.docx), plain text (.txt) or PDF file, and share its text to other apps. | Must | Proposal; survey (Word 9, text 7, PDF 7) | SO8 |
| FR-15 | When there is no internet connection, the system shall keep captured images on the phone and send them for recognition when a connection returns. | Should | Survey (send later 3); Section 3.7.4 | SO9 |
| FR-16 | The system shall let the user combine several pages into one document. | Should | Survey (essential 4, important 3) | SO8 |
| FR-17 | The system shall delete each uploaded image from the server as soon as its recognition result has been returned. | Must | Survey; guideline 15.4 | SO9 |
| FR-18 | The system shall let the user switch the interface between Amharic and English at any time. | Must | Survey (both languages 9) | SO8 |
| FR-19 | The system shall let the user create an optional account with an email address and a password, sign in (with a "Remember me" option to stay signed in), sign out and delete the account. | Should | Proposal (PostgreSQL); survey (optional 3, fine 2) | SO8, SO9 |
| FR-20 | When the user is signed in, the system shall back up the saved documents to the server and show them on any phone where the user signs in. | Should | Proposal; survey (optional 3, fine 2) | SO8, SO9 |
| FR-21 | When the user deletes the account, the system shall delete the account and all its documents from the server. | Should | Guideline 15.4 | SO9 |

Some functions are outside the scope of this project and are recorded as Won't requirements. As the proposal sets out, these are handwriting authentication, writer identification, the layout analysis of complex documents such as tables and forms, and recognition of languages other than Amharic. The survey adds one: recognition on the phone without a connection, wanted by five respondents,. It is recorded as future work.

The proposal plans to store documents in a server database (PostgreSQL). The design keeps this database for account holders and adds a copy of every saved document on the phone, so the application works without an account and without a connection. If the proposal does not already describe accounts, this refinement is recorded in the change log [TEAM: change log entry, if needed]. Section 4.7 designs both databases.

### 4.3.3 Non-Functional Requirements

Table 4.5 lists the non-functional requirements. Each has a measurable target and states how it is checked; the tests that check them are planned in Section 3.8.

**Table 4.5:** Non-functional requirements

| ID | Quality | Requirement and target | How it is checked | Priority |
| --- | --- | --- | --- | --- |
| NFR-01 | Performance | For a one-page photograph on a Wi-Fi or 4G connection, the recognized text and suggestions reach the phone within 30 seconds for at least 95% of requests (survey: 8 of 9 accept up to 30 seconds). | Timed requests from the test phones | Must |
| NFR-02 | Accuracy | The CRNN+CTC recognizer has a lower CER than the DocTR CRNN-VGG16 baseline on the same held-out test sets, and the difference is significant at the 5% level (SO6). As a user reference, 4 of 5 respondents accept 3 to 5 wrong words on a page they can fix. | Evaluation in Section 3.8.1 | Must |
| NFR-03 | Correction quality | Applying the top suggestion of the correction module gives a lower CER on the test sets than the recognizer output alone, and the share of marked words that were already correct is reported. | Evaluation in Section 3.8.4 | Should |
| NFR-04 | Usability | Representative users give the application a mean score of at least 68 on the System Usability Scale, the commonly used average (SO10). | Usability test in Section 3.8.7 | Should |
| NFR-05 | Localization | Every screen is available in Amharic and in English, switching takes effect without restarting, and Ethiopic text displays without missing or broken characters (survey: 9 of 9 want both languages). | Review of every screen in both languages | Must |
| NFR-06 | Compatibility | The application runs on the minimum Android and iOS versions supported by the Flutter release used [TEAM: exact versions from the project settings], and is tested on at least one phone of each (survey: 5 Android, 4 iPhone). | System tests on both platforms | Must |
| NFR-07 | Availability without a connection | Saved documents open and can be edited and exported without a connection; queued photographs are sent within one minute after the connection returns. | Tests with the network switched off and on | Should |
| NFR-08 | Privacy | The server keeps no copy of an uploaded image after its result is returned. For users without an account, it stores nothing that identifies them; for account holders, it stores only the email address, the password hash and the saved documents. | Inspection of server storage after test requests | Must |
| NFR-09 | Security | All traffic between the application and the server uses HTTPS; the server accepts only image files up to 10 MB; passwords are stored only as salted hashes; and each account can read only its own documents. | Security tests in Section 3.8.7 | Must |
| NFR-10 | Reliability | If the server does not answer within 60 seconds or returns an error, the application keeps the photograph and the text already entered, shows an error and offers to try again (twice the performance target in NFR-01). | Tests with the server stopped or slowed | Should |

### 4.3.4 System Constraints and Assumptions

A constraint is a fixed condition that the design must respect. An assumption is something the design takes to be true about its users and their documents. Table 4.6 lists both and the effect of each on the design.

**Table 4.6:** Constraints and assumptions, and their effect on the design

| ID | Constraint or assumption | Effect on the design |
| --- | --- | --- |
| C1 | The training data are images of single lines (Fidel and AHL-D 29K). | A page is divided into lines before recognition (Sections 4.5.3 and 4.8.1). |
| C2 | The training data contain Amharic only. | The system recognizes Amharic only and makes no claim about other languages. |
| C3 | Recognition runs on the server, as the proposal states. | Recognizing a new image needs a connection; without one, captured images wait and are sent later (Section 3.7.4). |
| C4 | Training uses the free Google Colab GPU, with a limit of 3 GPU-hours per run (Section 3.5.4). | The recognition model must train within this limit; TrOCR remains a comparison only. |
| C5 | Both datasets are licensed for non-commercial use only (Section 3.4.1). | The system is built for academic, non-commercial use; distribution of the trained models is checked against the licences. |
| C6 | The project has four members and two semesters. | The minimum scope is CRNN+CTC, correction and the application (risk R3); requirements are ranked by priority (Section 4.3.5). |
| C7 | Data from people may be collected only after ethical approval (guideline 15.4). | Requirements from users come after approval; answers are stored without names or contact details. |
| C8 | The group's test phones are Android phones (Table 3.6), but 4 of 9 survey respondents use an iPhone. | The application avoids features that work on one platform only, and the group needs access to an iPhone for testing (NFR-06). |
| A1 | Users photograph pages in reasonable light and in focus, with the page filling most of the photograph. | The application guides the capture and lets the user retake a photograph. |
| A2 | The text is written in horizontal lines, without tables, columns or drawings. | Line division handles single-column text; complex layouts are out of scope. |
| A3 | Users have a smartphone with a camera and at least occasional internet access. | Recognition on the server, with images held on the phone until a connection is available. |
| A4 | Users read the result before using it, because correction reduces errors but does not remove them all (proposal). | The review and edit step comes before saving and exporting, and uncertain words are highlighted with suggestions. |
| A5 | The dataset transcriptions are correct, apart from errors found during error analysis (Section 3.4.5). | Evaluation results depend on the quality of these labels. |

### 4.3.5 Requirements Prioritization and Specification

Requirements are ranked with the MoSCoW method, which sorts them into four groups:

- **Must:** without it the system does not meet its objectives. Must requirements form the minimum scope.
- **Should:** important and planned, but the system still works without it. A Should requirement is dropped only with the advisor's agreement.
- **Could:** included if time allows.
- **Won't:** outside the scope of this project. These are listed so that the scope stays clear.

MoSCoW was chosen over a numbered ranking because its groups match the decisions the project has to make about scope: what forms the minimum system, what is added if time allows, and what is left out.

Each requirement is specified in the same form. It has an identifier (FR-01 for functional and NFR-01 for non-functional requirements), one testable statement written as "The system shall …", a priority, its source (survey, interview, observation, test of existing applications, literature or proposal) and the specific objective it serves. Each non-functional requirement also has a measurable target and states how it is measured.

The advisor approves the requirements specification at the requirements baseline gate, before the design is finalized: [TEAM: approval date]. Later changes are recorded in the change log with their reason and their effect on scope, schedule and testing, as guideline Section 7.3 requires.

## 4.4 Use Case Modeling

### 4.4.1 Identification of System Actors

The system has one primary actor, the User, introduced in Section 4.2.3. The User's goal is to turn a handwritten Amharic page into correct, editable digital text and to keep or share that text. Every use case in Figure 4.3 is started by the User. The camera, the gallery and the phone's storage are reached through the phone's operating system inside the use cases, so they are not drawn as actors.

### 4.4.2 Use Case Diagram

Figure 4.3 shows the use cases in UML 2.x notation. Each oval is one of the eleven use cases and the line from the User shows who starts it. A dashed arrow marked «include» means that one use case always performs another: capturing a photo or choosing an image always leads to recognition. A dashed arrow marked «extend» means that a use case adds optional behaviour to another under a condition: retaking the photo happens only when the image is not good enough, and backing up documents is added to saving only when the user is signed in (shown by the condition [signed in]).

![Figure 4.3: Use case diagram of the system](figures/usecase.png)

**Figure 4.3:** Use case diagram of the system

### 4.4.3 Use Case Descriptions

Tables 4.7 to 4.17 describe the use cases. Each gives the actor, the conditions before and after, the main flow of steps, the alternative flows and the functional requirements it covers.

**Table 4.7:** Use case UC-01, Capture page photo

| UC-01 | Capture page photo |
| --- | --- |
| Actor | User |
| Preconditions | The application is open and has permission to use the camera. |
| Main flow | 1. The user chooses to capture a page.<br>2. The application opens the camera with guidance for framing the page.<br>3. The user takes the photograph.<br>4. The user rotates or crops the image if needed.<br>5. The application performs UC-03 Recognize text. |
| Alternative flows | 2a. Camera permission is refused: the application explains why it is needed and offers UC-02 instead.<br>3a. The image is too dark, blurred or small: UC-08 Retake photo.<br>4a. The user adds another page to the same document and repeats steps 3 and 4. |
| Postconditions | An image of the page has been sent for recognition. |
| Requirements | FR-01, FR-03, FR-04, FR-16 |

**Table 4.8:** Use case UC-02, Choose image from gallery

| UC-02 | Choose image from gallery |
| --- | --- |
| Actor | User |
| Preconditions | The application is open and has permission to read the gallery. |
| Main flow | 1. The user chooses to upload an image.<br>2. The application opens the phone's image picker.<br>3. The user selects an image.<br>4. The user rotates or crops the image if needed.<br>5. The application performs UC-03 Recognize text. |
| Alternative flows | 3a. The user cancels: the application returns to the start screen.<br>3b. The file is not an image the application can read: the application says so and returns to the picker.<br>3c. The user selects several images, one per page, for the same document. |
| Postconditions | An image of the page has been sent for recognition. |
| Requirements | FR-02, FR-03, FR-16 |

**Table 4.9:** Use case UC-03, Recognize text

| UC-03 | Recognize text |
| --- | --- |
| Actor | User (started through UC-01 or UC-02) |
| Preconditions | The application holds a page image. |
| Main flow | 1. The application sends the image to the server and shows that recognition is in progress.<br>2. The server divides the page into lines.<br>3. The server recognizes each line with the CRNN+CTC model.<br>4. The server passes the text through the correction module, which marks uncertain words and proposes corrections.<br>5. The server returns the text, the marked words and their suggestions, and deletes the image.<br>6. The application performs UC-04 Review and edit text. |
| Alternative flows | 1a. There is no internet connection: the application keeps the image, tells the user, and sends it when a connection returns.<br>2a. No text lines are found: the application says so and returns the user to UC-01 or UC-02.<br>5a. The server does not answer in time: the application shows an error and offers to try again. |
| Postconditions | The recognized text and the suggestions are shown to the user; the uploaded image is no longer on the server. |
| Requirements | FR-05, FR-06, FR-07, FR-08, FR-15, FR-17 |

**Table 4.10:** Use case UC-04, Review and edit text

| UC-04 | Review and edit text |
| --- | --- |
| Actor | User |
| Preconditions | Recognized text and suggestions have returned from the server. |
| Main flow | 1. The application shows the text with the marked words highlighted.<br>2. For each highlighted word, the user picks one of the suggestions or keeps the word as recognized.<br>3. The user edits any remaining errors.<br>4. The user chooses to save (UC-05) or to export (UC-07). |
| Alternative flows | 2a. The user keeps all words as recognized at once.<br>4a. The user leaves without saving: the application asks for confirmation before discarding the text. |
| Postconditions | The text has been checked by the user. |
| Requirements | FR-09, FR-10 |

**Table 4.11:** Use case UC-05, Save document

| UC-05 | Save document |
| --- | --- |
| Actor | User |
| Preconditions | The user has reviewed the text (UC-04). |
| Main flow | 1. The user chooses to save.<br>2. The application suggests a title, which the user may change.<br>3. The application stores the document on the phone with its title and creation date.<br>4. The application confirms that the document is saved.<br>5. If the user is signed in, the application performs UC-11 Back up and restore documents. |
| Alternative flows | 3a. Saving fails: the application keeps the text on screen and shows an error. |
| Postconditions | The document appears in the list of saved documents. |
| Requirements | FR-11, FR-20 |

**Table 4.12:** Use case UC-06, Manage saved documents

| UC-06 | Manage saved documents |
| --- | --- |
| Actor | User |
| Preconditions | At least one document has been saved. |
| Main flow | 1. The user opens the list of saved documents.<br>2. The user opens, renames or deletes a document.<br>3. The application applies the change and updates the list. |
| Alternative flows | 1a. The user searches the list by words in the title or text.<br>2a. The user chooses to delete: the application asks for confirmation first. |
| Postconditions | The list reflects the user's change. |
| Requirements | FR-12, FR-13 |

**Table 4.13:** Use case UC-07, Export or share text

| UC-07 | Export or share text |
| --- | --- |
| Actor | User |
| Preconditions | A reviewed or saved document is open. |
| Main flow | 1. The user chooses to export.<br>2. The user picks a format.<br>3. The application creates the file and hands it to the phone's storage or share function. |
| Alternative flows | 2a. The user chooses to share the text directly to another app.<br>3a. The file cannot be written: the application shows an error. |
| Postconditions | The text is available outside the application. |
| Requirements | FR-14 |

**Table 4.14:** Use case UC-08, Retake photo

| UC-08 | Retake photo |
| --- | --- |
| Actor | User |
| Preconditions | The photograph taken in UC-01 is too dark, blurred or small. |
| Main flow | 1. The application explains what is wrong with the image and gives a tip, such as more light or holding the phone closer.<br>2. The user takes a new photograph.<br>3. UC-01 continues from step 4. |
| Alternative flows | 2a. The user chooses to continue with the original image. |
| Postconditions | A usable image is available, or the user has chosen to go on with the original. |
| Requirements | FR-04 |

**Table 4.15:** Use case UC-09, Change interface language

| UC-09 | Change interface language |
| --- | --- |
| Actor | User |
| Preconditions | The application is open. |
| Main flow | 1. The user opens the settings.<br>2. The user chooses Amharic or English.<br>3. The application shows every screen in the chosen language at once and remembers the choice. |
| Alternative flows | None. |
| Postconditions | The interface is in the chosen language. |
| Requirements | FR-18 |

**Table 4.16:** Use case UC-10, Manage account

| UC-10 | Manage account |
| --- | --- |
| Actor | User |
| Preconditions | The application is open and has an internet connection. |
| Main flow | 1. The user opens the account screen.<br>2. The user chooses to create an account, enters an email address and a password, and may tick "Remember me".<br>3. The server stores the account with a hash of the password and signs the user in.<br>4. The application performs UC-11 Back up and restore documents. |
| Alternative flows | 2a. The user already has an account and signs in with it.<br>2b. The email address is already used or the password is too short: the application says so.<br>2c. The user signs out: the documents on the phone stay, and backup stops.<br>2d. The user deletes the account after confirming: the server deletes the account and all its documents.<br>3a. The user did not tick "Remember me": the sign-in ends after 7 days, and the user signs in again to continue backing up. With it, the user stays signed in until signing out. |
| Postconditions | The user is signed in, signed out, or the account no longer exists. |
| Requirements | FR-19, FR-21 |

**Table 4.17:** Use case UC-11, Back up and restore documents

| UC-11 | Back up and restore documents |
| --- | --- |
| Actor | User (started through UC-10, or automatically after UC-05 and UC-06 while signed in) |
| Preconditions | The user is signed in. |
| Main flow | 1. The application sends the documents that changed on the phone to the server.<br>2. The server stores them under the user's account.<br>3. The application downloads the documents that changed on the server, such as those saved on another phone.<br>4. The list of saved documents shows the same documents on every phone. |
| Alternative flows | 1a. There is no connection: the changes wait on the phone and are sent when a connection returns.<br>3a. A document was changed on two phones: the most recent change is kept. |
| Postconditions | The phone and the server hold the same documents. |
| Requirements | FR-20 |

## 4.5 System Process Modeling

### 4.5.1 System Activity Diagrams

Figure 4.4 shows the main flow of the system as a UML 2.x activity diagram. The three swimlanes separate what the user does, what the mobile application does and what the server does. Rounded boxes are actions, diamonds are decisions with their conditions in square brackets, the filled circle is the start and the circled dot is the end.

![Figure 4.4: Activity diagram of the main flow, from capturing a page to saving or exporting it](figures/activity.png)

**Figure 4.4:** Activity diagram of the main flow, from capturing a page to saving or exporting it

The flow has three decision points. A photograph that is too dark, blurred or small is sent back for a retake (FR-04, UC-08). Without a connection, the application holds the photograph and sends it when the connection returns (FR-15). After review, the user either saves the document on the phone or exports it (FR-11, FR-14). The server's part ends by deleting the image (FR-17), so no copy remains once the result is on the phone.

### 4.5.2 Sequence Diagrams for Major System Activities

Figures 4.5 and 4.6 show the order of messages between the parts of the system for the two main activities, in UML 2.x sequence diagram notation. Each column is a participant with its lifeline below it. Solid arrows are requests, dashed arrows are replies, and an arrow that returns to its own lifeline is an action inside one participant. A box marked opt holds messages that happen only under its condition; a box marked loop repeats them.

Figure 4.5 shows a recognition request. The application sends the image to the backend in one HTTPS request (FR-05). The backend divides the page into lines, sends each line to the recognizer, passes the text and its character confidences to the correction module, deletes the image and returns one JSON result with the text, the marked words and their suggestions (FR-06 to FR-09, FR-17).

![Figure 4.5: Sequence diagram of a recognition request](figures/seq_recognize.png)

**Figure 4.5:** Sequence diagram of a recognition request

Figure 4.6 shows saving and exporting. Both run on the phone alone, so they work without a connection (NFR-07). The document is stored in the application's local storage (FR-11), and an exported file is passed to the phone's own save or share function (FR-14).

![Figure 4.6: Sequence diagram of saving and exporting a document](figures/seq_save_export.png)

**Figure 4.6:** Sequence diagram of saving and exporting a document

### 4.5.3 Handwritten Image Recognition Workflow

The recognition model reads one line of text at a time, because both training datasets contain single lines (constraint C1). The server must therefore divide each page photograph into lines before recognition. Table 4.18 gives the steps from the photograph to the corrected text, and the rest of this section explains how the page is divided into lines.

**Table 4.18:** Steps from a page photograph to corrected text

| Step | Name | What happens |
| --- | --- | --- |
| 1 | Check and prepare the page | The server checks the file (Section 4.6.3), converts the image to grayscale, reduces noise and separates the ink from the paper (binarization); Section 4.8.2 gives the details. |
| 2 | Straighten the page | The page is rotated by small angles, from −5° to +5° in steps of 0.5°. For each angle, the amount of ink in each pixel row is counted (the horizontal projection profile). The angle that gives the sharpest difference between rows of text and the gaps between them is kept. |
| 3 | Find the gaps in strips | The page is cut into vertical strips, 8 to start with, and the projection profile is computed for each strip on its own. The low points of each profile are the candidate gaps between lines. |
| 4 | Join the gaps across the page | Each gap is joined to the nearest gap at a similar height in the neighbouring strip, giving a separating path across the page for each pair of lines. Because each strip has its own gaps, the path can follow a line that slopes or curves. |
| 5 | Separate touching lines | Where two lines touch and a strip has no clear gap, the separating path is found as the route through the area between the two lines that crosses the least ink, so that it goes around letters instead of cutting through them. |
| 6 | Cut out the lines | The area between two neighbouring paths becomes one line image. It is trimmed to its ink, padded and scaled to the input height of the model, keeping its proportions. The lines are numbered from top to bottom. |
| 7 | Check the lines | Line images with almost no ink are dropped. A line much taller than the others is flagged as two lines that were not separated. If no line is found, the user is told and asked to retake the photograph (UC-03, flow 2a). |
| 8 | Recognize and correct | Each line is recognized with the CRNN+CTC model (Section 4.8), and the text is checked by the correction module (Section 4.9). |
| 9 | Return the result | The lines, the marked words and their suggestions are returned as JSON in reading order, and the image is deleted (FR-17). |

The projection profile was chosen because it is simple, fast, needs no training data and suits text written in horizontal lines (assumption A2). On its own, it fails on handwriting, where lines often slope, curve or touch. Steps 2, 4 and 5 are added for these three problems. Two other methods were considered. Grouping connected pieces of ink into lines copes with some slope, but the separate marks of Ethiopic characters and touching lines make the grouping unreliable. A trained text-line detector is the most robust, but it needs pages labelled with their lines, which neither dataset provides, and more computing time than the server and constraint C4 allow.

Because the datasets contain single lines only, they cannot be used to test line division. The group will photograph 20 handwritten pages, two from each of 10 different writers, and count, for each page, the lines that were divided correctly. Ten writers give a range of slant, spacing and touching lines, two pages each show whether the method works consistently for the same writer, and 20 pages give a few hundred lines, enough to report a reliable percentage. These pages are used only to test line division, never to train the model. The number of strips and the other settings of line division are tuned on 4 separate practice pages, not on the 20 test pages, and then fixed before the test, so that the reported result is not made to look better than it is. When line division fails, the user can still crop the image or retake the photograph (FR-03, FR-04). This method is the group's current choice and will be confirmed when it is tested on these pages [TEAM: confirm with the group].


## 4.6 Proposed System Architecture

### 4.6.1 Architectural Design Overview

The system follows a client-server architecture. The Flutter application on the phone holds the user interface, the saved documents and the queue of photographs waiting for a connection. The FastAPI server holds the recognition model and the correction module, and processes one image per request without keeping it. For users with an account, the server also keeps the accounts and a backup of their documents in a PostgreSQL database. Figure 4.7 shows the two sides and their layers.

![Figure 4.7: Layered architecture of the mobile application and the server](figures/arch_overview.png)

**Figure 4.7:** Layered architecture of the mobile application and the server

Two alternatives were considered. Running the models on the phone would allow recognition without a connection, which five survey respondents wanted, but it is outside the approved scope (constraint C3), and the models would have to be made small enough for phones of very different speeds. Requiring an account for every user would keep all documents on the server, but four of nine respondents preferred no account. Keeping documents only on the phone, with no accounts, would give no backup and no way to move to another phone. The chosen design keeps every saved document on the phone, so the application works without an account and without a connection, and adds the server backup only for users who sign in. It also lets the group update the model on the server without releasing a new version of the application.

### 4.6.2 Mobile Application Architecture

The application is divided into three layers, as Figure 4.7 shows. The presentation layer contains the screens. The application layer contains the services that the screens call: sending images, holding them while offline, storing documents, backing them up for signed-in users, exporting and switching language. The data layer is a SQLite database on the phone. Screens never call the server or the database directly; they go through the services, so each part can be tested with a stand-in, as the current recognition_service.dart already does with a fake recognition service. Table 4.19 lists the modules. The first three screens already exist in the repository (mobile/lib/screens); the others are added in FYP II.

**Table 4.19:** Modules of the mobile application

| Module | Responsibility | Requirements |
| --- | --- | --- |
| Capture and upload screen | Takes a photograph or opens the gallery; rotation, cropping and the image check | FR-01 to FR-04 |
| Review and edit screen | Shows the text with uncertain words highlighted and their suggestions; editing | FR-09, FR-10 |
| Documents screen | Lists, searches, opens, renames and deletes saved documents | FR-11 to FR-13 |
| Export screen | Chooses the format and hands the file or text to the phone | FR-14 |
| Settings screen | Switches the interface between Amharic and English | FR-18 |
| Account screen | Creates an account, signs in and out, and deletes the account | FR-19, FR-21 |
| Recognition client | Sends the image to POST /recognize and reads the JSON result | FR-05, NFR-01, NFR-10 |
| Offline queue | Holds photographs while there is no connection and sends them when it returns | FR-15, NFR-07 |
| Document store | Saves, reads, searches and deletes documents in the SQLite database | FR-11 to FR-13, FR-16 |
| Export service | Creates .docx, .txt and PDF files and calls the phone's share function | FR-14 |
| Account and sync service | Holds the sign-in token securely on the phone and sends and receives changed documents | FR-19, FR-20 |
| Language resources | Amharic and English text for every screen, and an Ethiopic font | FR-18, NFR-05 |

### 4.6.3 Backend Service Architecture

The backend is a FastAPI application organized as the repository already lays it out: routes define the endpoints, services run the processing, and models define the request and response formats (backend/app/routes, services and models). Table 4.20 lists the endpoints. The recognition model is loaded once when the server starts, not for every request. An uploaded image is kept in memory or in a temporary file only while its request is processed, and is deleted before the response is sent (FR-17). The accounts and the backed-up documents are kept in a PostgreSQL database (Section 4.7). Recognition does not use the database, so it works the same way for users with and without an account.

**Table 4.20:** Endpoints of the backend service

| Endpoint | Request | Response |
| --- | --- | --- |
| POST /recognize | One image file (JPEG or PNG, at most 10 MB) sent as a multipart form | JSON: the recognized lines, and for each word its text, whether it is uncertain and its suggested corrections; or an error message with its code |
| POST /auth/register | Email address and password | JSON with a sign-in token, or an error if the email is already used |
| POST /auth/login | Email address, password and the "Remember me" choice | JSON with a sign-in token and, with "Remember me", a renewal token; or an error |
| POST /auth/refresh | Renewal token | JSON with a new sign-in token and a new renewal token |
| POST /auth/logout | Renewal token | Confirmation that the renewal token is cancelled |
| GET /documents | Sign-in token; the time of the last sync | JSON with the account's documents changed since that time |
| PUT /documents/{id} | Sign-in token; the document's title, text and times | JSON confirming the stored version |
| DELETE /documents/{id} | Sign-in token | Confirmation that the document is deleted |
| DELETE /account | Sign-in token | Confirmation that the account and its documents are deleted |
| GET /health | None | JSON confirming that the service is running and the model is loaded |

POST /recognize and GET /health need no sign-in. Every other endpoint needs a valid sign-in token and works only on the documents of that token's account (Section 4.11.1). The server rejects a file that is not an image or is larger than 10 MB before any processing (NFR-09). Each error response has a clear code and message, so the application can tell the user what went wrong and keep the photograph for another try (NFR-10).

### 4.6.4 Recognition and NLP Correction Pipeline

The pipeline service runs the stages in Table 4.21 for each request. Sections 4.8 and 4.9 give the design of each stage in detail.

**Table 4.21:** Stages of the recognition and correction pipeline

| Stage | Input | Output | Detail |
| --- | --- | --- | --- |
| Input check | Uploaded file | Accepted image or an error | Section 4.6.3 |
| Page preprocessing | Page photograph | Cleaned page image | Section 4.8.2 |
| Line division | Cleaned page image | Line images in reading order | Sections 4.5.3, 4.8.1 |
| Recognition | Each line image | Text with a confidence for each character | Sections 4.8.3, 4.8.5 |
| Correction | Recognized text and confidences | Uncertain words with suggested corrections | Section 4.9 |
| Response | Lines, words and suggestions | JSON result; the image is deleted | Section 4.6.3 |

### 4.6.5 System Component Interaction

Figure 4.8 shows the components of the system and how they depend on each other, in UML 2.x component diagram notation. A dashed arrow means that one component uses another. The phone and the server meet at a single interface, the server API over HTTPS: the circle is the interface the server provides and the half circle is the application's use of it. Two components on the phone use it: the recognition client sends images, and the account and sync component sends and receives documents for signed-in users. On the server, the API routes pass images to the pipeline service and account requests to the account and document service, which alone reads and writes the PostgreSQL database. All other interaction stays inside one side, so the application and the server can be developed and tested separately against this interface (Section 3.2.3).

![Figure 4.8: Component diagram of the system](figures/component.png)

**Figure 4.8:** Component diagram of the system

### 4.6.6 Deployment Architecture

Figure 4.9 shows where each part runs, in UML 2.x deployment diagram notation. The application and its SQLite database run on the user's phone. The backend runs in a Python environment with the Uvicorn web server, together with the trained model weights and the resources of the correction module. The PostgreSQL database server runs on the same machine. During development and testing the server is a team laptop on the same network as the test phones. Later, so that people outside the team can try the system, the same backend is moved to a free hosting service. The two devices communicate only over HTTPS, through Wi-Fi or mobile data. On the laptop, HTTPS uses a certificate made for testing.

![Figure 4.9: Deployment diagram of the system](figures/deployment.png)

**Figure 4.9:** Deployment diagram of the system

The models are trained separately on Google Colab (Section 3.5.4) and copied to the server as files, so training is not part of the deployed system.

## 4.7 Database Design

### 4.7.1 Database Design Overview

The system has two databases with different jobs. A SQLite database on each phone holds the user's saved documents, the photographs waiting for a connection, and the application's settings. Every user has it, with or without an account, so saved documents can be opened, edited and exported without a connection (NFR-07). A PostgreSQL database on the server holds the accounts, a backup copy of the documents of users who sign in (FR-19, FR-20), and a record of each phone where a user chose "Remember me". Recognition uses neither database: images are never stored in a database, and the server deletes them after each request (FR-17).

SQLite was chosen for the phone because it is a single file inside the application, needs no separate server, and is supported in Flutter through the sqflite package. Storing documents as plain files was rejected because searching and listing them (FR-12, FR-13) would mean reading every file. PostgreSQL was kept for the server, as the proposal plans, because it enforces the link between accounts and their documents, supports deleting an account together with all its documents in one step (FR-21), and is free to run on a team laptop and on free hosting services.

The two databases are linked through the document identifier. Each document gets a random universally unique identifier (UUID) when it is first saved on the phone, and keeps the same identifier on the server. When the user is signed in, the application sends the documents changed since the last synchronization and receives those changed on other phones (UC-11). When the same document was changed on two phones, the version with the later updated_at time is kept. A deleted document is not removed at once but marked with is_deleted, so the deletion also reaches the user's other phones. The server removes marked documents permanently after 30 days.

### 4.7.2 Entity Relationship Diagram

Figure 4.10 shows the entities of both databases in crow's foot notation. Each box is a table, PK marks the primary key and FK the foreign key. The line between users and documents on the server means that each document belongs to exactly one user and a user owns zero or more documents; users and sessions are related in the same way. The dashed arrow is not a database relationship: it shows that a document on the phone and its backup on the server share the same identifier.

![Figure 4.10: Entity relationship diagram of the phone and server databases](figures/erd.png)

**Figure 4.10:** Entity relationship diagram of the phone and server databases

### 4.7.3 Database Tables and Relationships

Table 4.22 lists the tables, what each holds and how they relate. The tables are in third normal form: each field depends only on the key of its table, and no fact is stored twice within one database. The only repeated data is the backup copy of a document on the server, which is intended. A document is stored as one text, because the user reviews, edits and exports it as a whole; when several pages are combined into one document (FR-16), their texts are joined in page order and page_count records how many pages it has.

**Table 4.22:** Tables of the two databases

| Table | Database | Holds | Relationships and rules |
| --- | --- | --- | --- |
| documents | SQLite (phone) | Each saved document: title, text, number of pages, times, and whether it was deleted or synchronized | None on the phone; same id as the server copy |
| pending_images | SQLite (phone) | Each photograph waiting to be recognized while there is no connection (FR-15) | None; the row and its image file are deleted once a result returns |
| settings | SQLite (phone) | Interface language, the email of the signed-in account and the time of the last synchronization | None |
| users | PostgreSQL (server) | One row per account: email and password hash | One user owns zero or more documents and zero or more sessions |
| sessions | PostgreSQL (server) | One row per phone where the user chose "Remember me": a hash of its renewal token | user_id references users; deleting a user deletes the user's sessions (ON DELETE CASCADE) |
| documents | PostgreSQL (server) | The backup copy of each document of a signed-in user | user_id references users; deleting a user deletes the user's documents (ON DELETE CASCADE, FR-21) |

The sign-in token is not stored in either database. It is kept in the phone's secure storage (Section 4.11.1), so it is not exposed if the database file is copied. The photographs waiting in pending_images are stored as files in the application's private folder, and the table holds only their paths.

The server database has two indexes beyond the primary keys: a unique index on users.email, so one email address cannot have two accounts, and an index on documents (user_id, updated_at), so the documents of one user changed since a given time (GET /documents) are found without reading the whole table. On the phone, the documents list is sorted by updated_at, and the search in FR-13 matches words in title and body_text. If this search proves too slow for a large number of documents, SQLite's full-text search (FTS5) will be tested with Amharic text.

### 4.7.4 Data Dictionary

Tables 4.23 and 4.24 define every field. Times are stored in Coordinated Universal Time (UTC): as ISO 8601 text in SQLite, which has no date type, and as timestamp with time zone in PostgreSQL. All text is stored in UTF-8, which covers the Ethiopic script.

**Table 4.23:** Data dictionary of the phone database (SQLite)

| Table | Field | Type | Constraints | Description |
| --- | --- | --- | --- | --- |
| documents | id | TEXT | Primary key | UUID created when the document is first saved |
| documents | title | TEXT | Not null | Title given by the user; suggested from the first line of text |
| documents | body_text | TEXT | Not null | The reviewed Amharic text of all pages |
| documents | page_count | INTEGER | Not null, at least 1 | Number of pages combined in the document |
| documents | created_at | TEXT | Not null | Time the document was first saved |
| documents | updated_at | TEXT | Not null | Time of the last change; used to settle conflicts |
| documents | is_deleted | INTEGER | 0 or 1, default 0 | 1 when the user deleted the document but the deletion is not yet synchronized |
| documents | synced_at | TEXT | Null allowed | Time of the last successful backup; null if never backed up |
| pending_images | id | INTEGER | Primary key, auto-increment | Number of the waiting photograph |
| pending_images | file_path | TEXT | Not null | Path of the image file in the application's private folder |
| pending_images | captured_at | TEXT | Not null | Time the photograph was taken or chosen |
| pending_images | attempts | INTEGER | Not null, default 0 | Number of times sending has been tried |
| pending_images | status | TEXT | waiting, sending or failed | Current state of the photograph in the queue |
| settings | key | TEXT | Primary key | Name of the setting: language, account_email or last_sync_at |
| settings | value | TEXT | Null allowed | Value of the setting, such as am or en for the language |

**Table 4.24:** Data dictionary of the server database (PostgreSQL)

| Table | Field | Type | Constraints | Description |
| --- | --- | --- | --- | --- |
| users | id | UUID | Primary key | Identifier of the account |
| users | email | VARCHAR(254) | Not null, unique, stored in lower case | Email address used to sign in |
| users | password_hash | VARCHAR(60) | Not null | bcrypt hash of the password; the password itself is never stored |
| users | created_at | TIMESTAMPTZ | Not null | Time the account was created |
| users | last_login_at | TIMESTAMPTZ | Null allowed | Time of the last successful sign-in |
| documents | id | UUID | Primary key | Same identifier as the document on the phone |
| documents | user_id | UUID | Not null, foreign key to users.id, ON DELETE CASCADE | Account that owns the document |
| documents | title | TEXT | Not null | Title of the document |
| documents | body_text | TEXT | Not null | Text of the document |
| documents | page_count | INTEGER | Not null, at least 1 | Number of pages combined in the document |
| documents | created_at | TIMESTAMPTZ | Not null | Time the document was first saved on a phone |
| documents | updated_at | TIMESTAMPTZ | Not null | Time of the last change on any phone |
| documents | is_deleted | BOOLEAN | Not null, default false | True when deleted on a phone; the row is removed after 30 days |
| sessions | id | UUID | Primary key | Identifier of the session |
| sessions | user_id | UUID | Not null, foreign key to users.id, ON DELETE CASCADE | Account the session belongs to |
| sessions | token_hash | CHAR(64) | Not null, unique | SHA-256 hash of the renewal token; the token itself is never stored |
| sessions | created_at | TIMESTAMPTZ | Not null | Time of the sign-in that created the session |
| sessions | last_used_at | TIMESTAMPTZ | Not null | Time the renewal token was last used |

## 4.8 Handwritten Text Recognition Model Design

### 4.8.1 Recognition Pipeline Architecture

The recognizer is the CRNN+CTC model in the repository (ml/src/model.py). The server loads its trained weights and character list once at start-up (ml/src/inference.py) and keeps the model in memory. For each request, the line images produced by line division (Section 4.5.3) are prepared as described in Section 4.8.2 and passed through the model in batches of 16 lines. For every line the model returns the most likely text and, for each character, a confidence. The text and the confidences go to the correction module (Section 4.9). Figure 4.11 shows the model from the line image to the text.

![Figure 4.11: The CRNN+CTC recognizer, from a line image to text](figures/crnn.png)

**Figure 4.11:** The CRNN+CTC recognizer, from a line image to text

CRNN+CTC is the primary model because it is the approach most used in the Amharic and Ethiopic studies reviewed in Chapter 2, it is small enough to train within the free Colab limit (constraint C4) and to run on a laptop without a GPU, and it needs no character-by-character alignment between image and text, which neither dataset provides. TrOCR is designed as a comparison only (Section 4.8.4).

### 4.8.2 Image Input and Preprocessing Design

Preprocessing happens at two levels. At the page level, the photograph is converted to grayscale and cleaned of small noise, and a binary (black and white) copy is made with a threshold chosen from the image itself (Otsu's method). The binary copy is used only to straighten the page and find the lines (Section 4.5.3); the line images themselves are cut from the grayscale page, because the model is trained on grayscale images.

At the line level, every line image is prepared with one rule, the same in training, in testing and on the server, so that the model always sees the same kind of input:

- it is converted to a single grayscale channel;
- it is scaled to 64 pixels high, keeping its proportions;
- if it is then wider than 512 pixels, it is scaled down further until it is 512 pixels wide, and filled with white above and below up to 64 pixels high;
- if it is narrower than 512 pixels, it is filled with white on the right up to 512 pixels wide;
- its pixel values are divided by 255, giving values from 0 to 1.

Two other rules were considered. Resizing every line straight to 64 × 512, as the current code does (ml/src/dataset.py), stretches short lines and squeezes long ones, so the same letter looks different from line to line. The comparison notebooks keep the proportions but choose the padded width from the length of the reference text, which is not known when the system is used, so a model tested that way can look better than it will be on the phone. The chosen rule keeps the shape of the handwriting and depends only on the image. The current model was trained with the first rule and the older vocabulary, so it will be retrained with the chosen rule and the fixed vocabulary (Section 4.8.5). Retraining is needed because a model learns the exact look of its training images: lines that keep their shape and have white padding look different from the stretched lines it learned on, and its accuracy would drop if it were given them without retraining. The training run is otherwise the same. ml/src/dataset.py and ml/src/inference.py will use one shared function for this rule, so that training and the server cannot drift apart.

During training only, the images are randomly varied in contrast and brightness and sometimes auto-contrasted (ml/src/dataset.py), so that the model copes with photographs taken in different light. No variation is applied at test time or on the server.

### 4.8.3 CRNN+CTC Model Architecture

Table 4.25 lists the layers of the model, taken from the code that produced the reported results (ml/src/model.py), with the shape of the output after each layer for one input line. Shapes are given as channels × height × width. The convolutional layers turn the image into features. The last two pooling layers halve the height but not the width, so that the image keeps enough positions along the line for long lines. The remaining height is then averaged, leaving a sequence of 128 feature vectors from left to right. The bidirectional LSTM reads this sequence in both directions, so each position also sees the letters before and after it, and the linear layer gives, for each position, a score for every character and for the CTC blank.

**Table 4.25:** Layers of the CRNN+CTC model

| # | Layer and settings | Output shape | Parameters |
| --- | --- | --- | --- |
| – | Input: grayscale line image | 1 × 64 × 512 | – |
| 1 | Convolution 64 filters, 3 × 3; BatchNorm; ReLU; max pooling 2 × 2 | 64 × 32 × 256 | 768 |
| 2 | Convolution 128 filters, 3 × 3; BatchNorm; ReLU; max pooling 2 × 2 | 128 × 16 × 128 | 74,112 |
| 3 | Convolution 256 filters, 3 × 3; BatchNorm; ReLU | 256 × 16 × 128 | 295,680 |
| 4 | Convolution 256 filters, 3 × 3; BatchNorm; ReLU; max pooling 2 × 1 | 256 × 8 × 128 | 590,592 |
| 5 | Convolution 512 filters, 3 × 3; BatchNorm; ReLU | 512 × 8 × 128 | 1,181,184 |
| 6 | Convolution 512 filters, 3 × 3; BatchNorm; ReLU; max pooling 2 × 1 | 512 × 4 × 128 | 2,360,832 |
| 7 | Average pooling over the height | 128 × 512 (sequence) | 0 |
| 8 | Bidirectional LSTM, 2 layers, 256 units each way, dropout 0.2 | 128 × 512 | 3,153,920 |
| 9 | Linear layer | 128 × 618 | 317,034 |
| – | Total trainable parameters | | 7,974,122 |

The model is trained with the CTC loss, which compares the scores at the 128 positions with the reference text without needing to know where each character is in the image. Training settings (AdamW optimizer, learning rate 0.001, weight decay 0.0001, early stopping on validation CER) are part of the method in Chapter 3 and are recorded in the model card (ml/docs/model-card.md) and in results/metrics/config.json.

### 4.8.4 Proposed TrOCR Comparison Architecture

TrOCR is trained only if time and the Colab limit allow, as the proposal states, and it is used only to compare with CRNN+CTC; it is not planned for the server. The design follows the group's comparison notebooks (ml/notebooks). The starting point is the pretrained model microsoft/trocr-small-handwritten, which pairs a Vision Transformer encoder, which reads the image in small patches, with a Transformer decoder, which writes the text one token at a time. It was trained on English, so its word-piece tokenizer cannot write Ethiopic. It is therefore given a character vocabulary instead: the decoder's input and output layers are resized to the new vocabulary and started again from random values, while the rest of the pretrained model is kept and fine-tuned.

**Table 4.26:** The two recognition models compared

| Item | CRNN+CTC (primary) | TrOCR (comparison) |
| --- | --- | --- |
| Image reader | Six convolutional layers | Vision Transformer encoder (pretrained) |
| Text writer | Bidirectional LSTM and linear layer; all characters at once | Transformer decoder; one character after another |
| Training objective | CTC loss | Cross-entropy on the next character |
| Starting point | Trained from scratch | Pretrained on English handwriting, then fine-tuned |
| Output vocabulary | Fixed list of 616 characters, plus the CTC blank and an unknown symbol | The same 616 characters, plus start, end, padding and unknown tokens |
| Decoding | Greedy CTC decoding | Greedy or beam search generation |
| Size | About 8.0 million parameters | About 62 million parameters [TEAM: confirm from the notebook output] |
| Role in the system | Runs on the server | Comparison only |

### 4.8.5 Character Vocabulary and Output Representation

The model recognizes characters, not words, because Amharic words take many forms and a word list could never cover them all. The vocabulary is a fixed list built from Unicode ranges, not from the data: the Ethiopic block (U+1200 to U+137F, which includes the Ethiopic punctuation and numerals), the Ethiopic Supplement (U+1380 to U+139F) and Ethiopic Extended (U+2D80 to U+2DDF), the printable ASCII characters (space, Latin letters, digits and punctuation) and nine common typographic marks such as « » and …. This gives 616 characters. The linear layer therefore has 618 outputs: index 0 is the CTC blank, index 1 is an "unknown" symbol for any character outside the list, and indices 2 to 617 are the characters.

A fixed list was chosen over the earlier list taken from the training transcriptions (251 characters, build_vocab in ml/src/data_prep.py) for three reasons. It is the same for both datasets and every training run, so results can be compared. It does not depend on which writers fall into the training split, so the test data cannot influence it. And it lets the system represent a rare character that the training data happen to lack, instead of silently dropping it. Characters with no training examples are still unlikely to be recognized, and the correction module (Section 4.9) can catch some of these cases. The list is saved with the model weights so that the server decodes with exactly the same list. Text is to be normalized to Unicode NFC form before training, evaluation and use, so that the same character is always stored the same way [TEAM: add the fixed list and this normalization to ml/src/data_prep.py, which does neither yet].

The model gives, for each of the 128 positions in a line, a probability for each of the 618 outputs. Greedy CTC decoding (ml/src/decode.py) takes the most likely output at each position, merges repeated outputs and removes blanks. Because of this, a line of 128 positions can hold at most 128 characters, and fewer when the same character is written twice in a row [TEAM: check that the longest line in the datasets fits]. For each character kept, its confidence is the highest probability it received among the positions that produced it. The confidences are passed to the correction module, which uses them to decide which words are uncertain (Section 4.9). Beam search decoding, which keeps several candidate texts instead of one, can be tried if it lowers the CER without exceeding the time limit in NFR-01.

## 4.9 NLP-Based Text Correction Module Design

### 4.9.1 Correction Module Architecture

[TO WRITE]

### 4.9.2 Text Processing and Normalization

[TO WRITE]

### 4.9.3 Error Detection and Correction Workflow

[TO WRITE]

### 4.9.4 Integration with the Recognition Component

[TO WRITE]

## 4.10 User Interface Design

### 4.10.1 User Interface Design Principles

The interface is designed as low-fidelity wireframes: simple drawings that fix what each screen contains and how the user moves between screens, but not the final colours or graphics. The wireframes extend the three screens that already exist in the repository (capture, review and export, in mobile/lib/screens) and add the screens that the requirements call for. They follow these principles, most of which come from the survey in Section 4.3.1:

- **Few steps to the result.** Recognizing a page takes three actions: take or choose a photograph, adjust it, and tap Recognize text. The three main areas, Capture, Documents and Settings, are always reachable from a bar at the bottom of the screen.
- **Two languages.** Every label exists in Amharic and in English, and the language can be switched at any time without restarting (FR-18, NFR-05). Ethiopic text is shown in the Noto Sans Ethiopic font, at a size large enough to tell similar characters apart.
- **The user decides.** The application never changes the recognized text by itself. Uncertain words are highlighted, and the user picks a suggestion, keeps the word or edits it (FR-09), as eight of nine respondents asked.
- **Clear feedback.** The application always shows what is happening: recognition in progress, photographs waiting for a connection, whether documents are backed up, and what went wrong when something fails (NFR-10).
- **Preventing errors.** Problems are caught as early as possible: the page guide helps users frame the page, poor photographs are flagged before they are sent (FR-04), and deleting a document asks for confirmation.
- **Visible privacy.** The application tells the user that photographs are deleted from the server after recognition, and that an account is optional.
- **Easy to tap.** Buttons are large and placed within reach of the thumb, with primary actions in a filled colour and secondary actions in outline.

The wireframes show the English interface with Amharic content; the Amharic interface has the same layout. They will be checked with representative users in the usability test (Section 3.8.7, NFR-04).

### 4.10.2 Image Capture and Upload Interface

Figure 4.12 shows how a page is captured. The start screen (a) offers the two ways to provide a page, taking a photograph or choosing one from the gallery (FR-01, FR-02), with a short tip on lighting and framing. When photographs are waiting for a connection, a notice at the top says how many and that they will be sent automatically (FR-15). The camera screen (b) shows a frame that the page should fill, which supports assumption A1. On the adjust screen (c) the user can rotate and crop the image and add further pages to the same document (FR-03, FR-16). If the image is too dark, blurred or small, a warning offers a retake before anything is sent (FR-04, UC-08).

![Figure 4.12: Wireframes of capturing and adjusting a page photograph](figures/wf_capture.png)

**Figure 4.12:** Wireframes of capturing and adjusting a page photograph

### 4.10.3 Recognition Results and Text Editing Interface

Figure 4.13 shows the screens from recognition to the reviewed text. While the server works, a progress screen (a) tells the user what is happening, how long it usually takes (NFR-01) and that the photograph is deleted from the server afterwards (FR-17); the user can cancel. The review screen (b) shows the recognized text line by line, with the words that the correction module marked as uncertain highlighted, and a count of how many need checking (FR-09). Tapping a highlighted word opens a panel (c) that shows the word as recognized and its suggested corrections, with the best match first. The user picks a suggestion, keeps the word as recognized, or edits it by hand (FR-09, FR-10). Any part of the text can also be edited directly. From the review screen the user saves the document or exports it.

![Figure 4.13: Wireframes of recognition progress, review and correction suggestions](figures/wf_review.png)

**Figure 4.13:** Wireframes of recognition progress, review and correction suggestions

### 4.10.4 Document Storage and Export Interface

Figure 4.14 shows the screens for documents, export and settings. The documents screen (a) lists the saved documents with their title, number of pages and date, newest first, with a search box for words in the title or text (FR-12, FR-13). The menu beside each document opens, renames or deletes it. For signed-in users, a line at the top shows when the documents were last backed up (FR-20). The export panel (b) offers a Word document, plain text or PDF file, or shares the text directly to another application (FR-14). The settings screen (c) switches the language between Amharic and English (FR-18) and holds the optional account: the user can sign in, with the "Remember me" option, or create an account (FR-19). When signed in, the same area shows the email address and buttons to sign out or delete the account (FR-21).

![Figure 4.14: Wireframes of saved documents, export and settings](figures/wf_docs.png)

**Figure 4.14:** Wireframes of saved documents, export and settings

## 4.11 Security and Privacy Design

### 4.11.1 User Authentication and Access Control, if applicable

Accounts are optional (Section 4.3.1), so authentication applies only to the backup of documents. Recognition is open to every user without signing in, and the server keeps nothing from a recognition request.

An account is identified by an email address and protected by a password of at least eight characters. The server never stores the password itself: it stores a salted hash made with bcrypt, a hashing method designed to be slow so that stolen hashes are hard to reverse. After a correct sign-in, the server returns a signed sign-in token (a JSON Web Token), which the application sends with each document request. The sign-in screen has a "Remember me" option. Without it, the sign-in token expires after 7 days and the user signs in again. With it, the server also returns a long, random renewal token, and the application uses it to get a new sign-in token whenever the old one expires, so the user stays signed in until signing out. The server stores only a hash of each renewal token, in the sessions table (Section 4.7), so that signing out, changing the password or deleting the account cancels it. Both tokens are kept in the phone's secure storage (Keychain on iOS, Keystore on Android), never in the SQLite database. Access control is by ownership: every document belongs to one account, and the server returns, changes or deletes a document only for the account that owns it. There are no administrator accounts in the application. Repeated failed sign-ins from the same address are slowed down to resist password guessing. Without an account, saved documents stay only on the phone, protected by the phone's own lock.

### 4.11.2 Image and Document Storage Security

The system handles two kinds of user data: page photographs and the text of saved documents. Each is protected where it is stored and while it travels.

**Photographs.** A photograph taken in the application is kept in the application's private folder, which other applications cannot read; it is not added to the phone's gallery unless the user chooses to. A photograph waiting for a connection stays in that folder and is deleted once its result has arrived (Section 4.7.3). On the server, the upload is held in memory or in a temporary file with a random name, and is deleted when the request ends, including when the request fails (FR-17). The server's logs record the time, the endpoint and the result code of each request, but never the image or the recognized text. Uploaded photographs are never used to train or improve the model.

**Documents on the phone.** The SQLite database is stored in the application's private storage, where the operating system keeps other applications out, and both Android and iOS encrypt this storage when the phone is locked with a PIN, pattern or password. The database itself is not encrypted again; adding an encrypted database (for example SQLCipher) was considered but left out, because the phone's own protection already covers this case and a second layer would add the work and risk of managing encryption keys.

**Documents on the server.** The PostgreSQL server accepts connections only from the backend on the same machine, not from the internet. The backend connects with its own database user, which can read and write only the application's tables. The database password is kept in an environment variable on the server, never in the repository. All queries pass values as parameters, never by joining text into the query, which prevents SQL injection. Each document request is checked against the owner of the document (Section 4.11.1).

**In transit and at the entrance.** All traffic uses HTTPS (NFR-09). The server checks each upload before processing it: the file must be a JPEG or PNG image, judged by its content and not by its name, must be at most 10 MB, and must not be larger than 4,000 pixels on its longest side, so that a small file cannot expand into a huge image in memory. This is more than enough for a phone photograph of a page. Requests from one address are limited to 25 per minute, well above what one person photographing pages needs, to protect the service from overload.

Table 4.27 summarizes the main threats, taken from the OWASP lists of mobile and API risks that the guideline (Section 8.3) asks projects to consider, and the controls that address them.

**Table 4.27:** Main security threats and their controls

| Threat | Control in the design | Requirement |
| --- | --- | --- |
| Data read while travelling over the network | HTTPS for all traffic between application and server | NFR-09 |
| Stolen or guessed passwords | Passwords of at least eight characters; bcrypt hashes only; failed sign-ins slowed down | FR-19, NFR-09 |
| A user reading another user's documents | Every document request checked against the owner of the sign-in token | FR-20, NFR-09 |
| Stolen sign-in or renewal token | Tokens kept in the phone's secure storage; sign-in tokens expire after 7 days; renewal tokens stored only as hashes and cancelled on sign-out, password change or account deletion | FR-19 |
| Harmful or oversized uploads | File type checked by content; 10 MB and 4,000-pixel limits; at most 25 requests per minute from one address | NFR-09 |
| SQL injection | Parameterized queries only | NFR-09 |
| Database exposed to the internet | PostgreSQL reachable only from the backend; separate database user with limited rights; password outside the repository | NFR-08 |
| Photographs kept on the server | Uploads deleted after each request, also on failure; never logged | FR-17, NFR-08 |
| Lost or stolen phone | Documents in private storage, encrypted by the operating system when the phone is locked | NFR-08 |

The security tests in Section 3.8.7 check eight of these controls, each with a simple test: that all traffic uses HTTPS; that passwords appear in the database only as hashes; that a user signed in as one account cannot open a document of another; that wrong file types, files over 10 MB and images over 4,000 pixels are rejected; that SQL typed into the email field has no effect; that the 26th request in a minute from one address is refused; that no photograph remains on the server after a request; and that the database cannot be reached from outside the server. The lost-phone case cannot be tested directly; it relies on the encryption provided by the phone's operating system.

### 4.11.3 Data Privacy and Protection

The design collects as little personal data as it can. A user without an account gives no personal data at all. A user with an account gives only an email address, which is used to sign in and nothing else. The application has no advertising, analytics or tracking, and no data is shared with anyone outside the group. Table 4.28 lists every item of user data the system keeps, where, for how long, and who can reach it.

**Table 4.28:** User data kept by the system

| Data | Where it is kept | How long | Who can reach it |
| --- | --- | --- | --- |
| Page photograph | Phone (private folder); server only during the request | Until recognized, or until the user deletes it; on the server, until the request ends | The user; the server process, briefly |
| Saved document text | Phone (SQLite) | Until the user deletes it | The user |
| Backed-up document text | Server (PostgreSQL), account holders only | Until the user deletes it or the account; deleted documents removed after 30 days | The user, through the account |
| Email address and password hash | Server (PostgreSQL) | Until the account is deleted | The system only; the password itself is never stored |
| Renewal token hash | Server (PostgreSQL), "Remember me" only | Until sign-out, password change or account deletion | The system only |
| Settings (language, last sync time) | Phone (SQLite) | Until the application is removed | The user |

Users keep control of their data. They can delete any document, and the deletion reaches their other phones. They can delete their account, which removes it and all its documents and sessions from the server at once (FR-21). Removing the application removes everything stored on the phone. When an account is created, the notice in Table 4.29 explains what is stored and why, and the account is made only after the user ticks the box to agree. The notice is shown in the language the interface is set to.

**Table 4.29:** Privacy notice shown before an account is created

| Language | Notice |
| --- | --- |
| English | **Create an account (optional)**<br>With an account, your saved documents are backed up and you can open them on another phone. We store only your email address, your password in a protected form that cannot be read back, and the documents you save. We never keep your photos, never use your data to train the model, and never share it with anyone. You can delete any document, or your whole account, at any time in Settings; deleting the account removes everything from our server. You can keep using the app without an account.<br>☐ I agree    [Create account] |
| Amharic | **መለያ ይፍጠሩ (አማራጭ)**<br>መለያ ካለዎት ያስቀመጧቸው ሰነዶች ምትኬ ይቀመጥላቸዋል፤ በሌላ ስልክም ሊከፍቷቸው ይችላሉ። የምናስቀምጠው የኢሜይል አድራሻዎን፣ ተመልሶ ሊነበብ በማይችል የተጠበቀ መልክ የይለፍ ቃልዎን እና የሚያስቀምጧቸውን ሰነዶች ብቻ ነው። ፎቶዎችዎን አናስቀምጥም፤ መረጃዎን ሞዴሉን ለማሰልጠን አንጠቀምበትም፤ ለማንም አናጋራም። ማንኛውንም ሰነድ ወይም መለያዎን በሙሉ በማንኛውም ጊዜ በ“ቅንብሮች” ውስጥ መሰረዝ ይችላሉ፤ መለያውን ሲሰርዙ ሁሉም መረጃ ከአገልጋያችን ይጠፋል። መተግበሪያውን ያለ መለያም መጠቀም ይችላሉ።<br>☐ እስማማለሁ    [መለያ ፍጠር] |

[TEAM: a native Amharic speaker in the group to check the Amharic wording]

Data collected from people during the project follows the ethics rules of the guideline (Section 15.4). The survey answers are anonymous and contain no names or contact details (Section 4.3.1). The handwritten pages photographed to test line division (Section 4.5.3) and the sessions of the usability test are collected only with the written consent of each participant. They are kept in one Google Drive folder shared only with the four group members, never through a public link. Files are named with codes such as writer_01_page_03, never with people's names, and the signed consent forms are kept in a separate subfolder, so that a photograph cannot be linked to a person by looking at it. The whole folder is deleted after the final defense. Following the guideline (Section 15.3), no personal data are entered into public AI services. Both datasets are used under their non-commercial licences (constraint C5).

## 4.12 Requirements-to-Design Traceability

Tables 4.30 and 4.31 trace the objectives and requirements to the parts of the design that meet them, as the guideline (Section 7) requires. Table 4.30 links each specific objective of the proposal to the requirements and design sections that serve it. Table 4.31 links each functional requirement to its use case, the design elements that implement it, and the level at which it will be tested (Section 3.8) [TEAM: replace test levels with test case IDs once they exist]. Every functional requirement is covered by at least one design element and one test level, and no design element exists without a requirement behind it.

**Table 4.30:** Traceability from specific objectives to requirements and design

| Objective | Summary | Requirements | Where in the design |
| --- | --- | --- | --- |
| SO1 | Review the literature | – | Chapter 2; choices justified in Sections 4.5.3, 4.6.1 and 4.8.1 |
| SO2 | Gather and analyze requirements | All FR and NFR | Sections 4.2 to 4.4; Tables 4.3 to 4.17 |
| SO3 | Design the system | All FR and NFR | Sections 4.5 to 4.11; Figures 4.4 to 4.14 |
| SO4 | Prepare the datasets | NFR-02 | Sections 4.8.2 and 4.8.5; Chapter 3 |
| SO5 | Build the recognition model | FR-06, FR-07 | Sections 4.5.3 and 4.8; Figure 4.11 |
| SO6 | Train and evaluate the models | NFR-02 | Sections 4.8.3 and 4.8.4; Chapter 3 |
| SO7 | Analyze errors and build correction | FR-08, FR-09, NFR-03 | Section 4.9; Figure 4.13 |
| SO8 | Build the mobile application | FR-01 to FR-04, FR-09 to FR-14, FR-16, FR-18 to FR-20, NFR-04 to NFR-07 | Sections 4.6.2, 4.7 and 4.10; Figures 4.12 to 4.14 |
| SO9 | Integrate application and server | FR-05, FR-06, FR-15, FR-17, FR-19 to FR-21, NFR-01, NFR-08 to NFR-10 | Sections 4.6.3 to 4.6.6, 4.7 and 4.11 |
| SO10 | Test the system | All FR and NFR | Test levels in Table 4.31; Chapter 3 |
| SO11 | Document the project | – | This report; model card and datasheet in the repository |

**Table 4.31:** Traceability from functional requirements to use cases, design and tests

| FR | Use case | Design elements | Test level |
| --- | --- | --- | --- |
| FR-01 | UC-01 | Capture screen; camera with page guide (Figure 4.12) | System; usability |
| FR-02 | UC-02 | Capture screen; gallery picker (Figure 4.12) | System |
| FR-03 | UC-01, UC-02 | Adjust screen: rotate and crop (Figure 4.12) | System; usability |
| FR-04 | UC-08 | Image check and retake warning (Figure 4.12; Table 4.18, step 7) | Unit; system |
| FR-05 | UC-03 | Recognition client; POST /recognize; progress screen (Tables 4.19, 4.20; Figure 4.13) | Integration |
| FR-06 | UC-03 | Line division (Section 4.5.3; Table 4.18, steps 2 to 7) | Unit; test on photographed pages |
| FR-07 | UC-03 | CRNN+CTC recognizer (Section 4.8; Table 4.25) | Model evaluation (Section 3.8.1) |
| FR-08 | UC-03 | Correction module (Section 4.9) | Model evaluation (Section 3.8.4) |
| FR-09 | UC-04 | Highlighted words and suggestion panel (Figure 4.13) | System; usability |
| FR-10 | UC-04 | Review screen editing (Figure 4.13) | System |
| FR-11 | UC-05 | Document store; SQLite documents table (Tables 4.22, 4.23) | Unit; system |
| FR-12 | UC-06 | Documents screen (Figure 4.14) | System |
| FR-13 | UC-06 | Search in documents screen; search on title and body_text (Section 4.7.3) | Unit; system |
| FR-14 | UC-07 | Export service; export panel (Table 4.19; Figure 4.14) | System |
| FR-15 | UC-03 | Offline queue; pending_images table; waiting notice (Tables 4.19, 4.23; Figure 4.12) | Integration (network off and on) |
| FR-16 | UC-01 | Add page on adjust screen; page_count field (Figure 4.12; Table 4.23) | System |
| FR-17 | UC-03 | Image deleted after each request (Sections 4.6.3, 4.11.2) | Integration; security inspection |
| FR-18 | UC-09 | Settings screen; language resources (Table 4.19; Figure 4.14) | System; review of every screen |
| FR-19 | UC-10 | Account screen; /auth endpoints; users and sessions tables (Section 4.11.1; Tables 4.20, 4.24) | Integration; security |
| FR-20 | UC-11 | Account and sync service; /documents endpoints; server documents table (Section 4.7.1) | Integration (two phones) |
| FR-21 | UC-10 | DELETE /account; ON DELETE CASCADE (Tables 4.20, 4.24) | Integration; database inspection |

## References

[19] T. T. Chamisso, B. Guda, B. R. Adego, C. P. Sagbo, G. Z. Ashungafac, and A. Gueye, “Fidel: A large-scale sentence level Amharic OCR dataset (upanzi/fidel-dataset),” Hugging Face, 2025. [Online]. Available: https://huggingface.co/datasets/upanzi/fidel-dataset (accessed Dec. 10, 2026).

[20] M. K. Zewde, “AHLD-29k: A line-level Amharic handwritten text dataset (misiker/AHLD-29k),” Hugging Face, 2026. [Online]. Available: https://huggingface.co/datasets/misiker/AHLD-29k (accessed Dec. 10, 2026).
