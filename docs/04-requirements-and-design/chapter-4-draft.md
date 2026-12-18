# Chapter 4: Requirements Analysis and Design

## 4.1 Introduction

This chapter states what the system must do and how it is designed. It responds to two specific objectives of the approved proposal: SO2, to gather and analyze the requirements, and SO3, to design the architecture, the database and the user interface. It also gives the design of the recognition model and the correction module, whose development and evaluation methods are described in Chapter 3.

Section 4.2 describes the system, its boundary and the people involved. Section 4.3 states the requirements, which the advisor approves at the requirements baseline before the design is finalized. Sections 4.4 and 4.5 model how users work with the system and how it processes an image. Sections 4.6 to 4.11 give the architecture, the database, the recognition model, the correction module, the user interface, and security and privacy. Section 4.12 traces each objective and requirement to the part of the design that meets it.

## 4.2 System Overview and Scope

### 4.2.1 Overview of the Proposed Mobile Application

The proposed system is a mobile application, supported by a server, that turns a photograph of handwritten Amharic text into corrected, editable digital text. The user photographs a page with the phone camera or chooses an existing image from the phone's gallery. The application sends the image to the server. The server prepares the image, divides the page into lines, recognizes each line with the CRNN+CTC model and passes the text through the NLP correction module, which marks the words it is unsure about and proposes corrections. The server then deletes the image. The application shows the text with the marked words highlighted. For each one, the user picks a suggestion or keeps the word, fixes any remaining errors, and saves the document on the phone or exports it. The application has no user accounts; saved documents stay on the user's phone.

The system covers handwritten Amharic written in the Ethiopic script, in lines on a page. As the proposal sets out, it does not cover the layout analysis of complex documents, handwriting authentication, writer identification, or languages other than Amharic. Recognition runs on the server, so a new image can be recognized only with an internet connection; documents that are already saved remain available without one (Section 3.7.4).

### 4.2.2 System Boundary and External Interfaces

Figure 4.1 shows the system and the external entities it exchanges data with, as a context diagram in data-flow diagram notation: the whole system is one process, drawn as a circle; each external entity is a rectangle; each arrow is a flow of data. Everything inside the circle belongs to the system: the mobile application with its local storage of saved documents, the backend service, the recognition model and the correction module. The datasets and the training of the models lie outside the running system. The models are trained separately, as described in Chapter 3, and are installed on the server as files.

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
| Accounts | Prefer no account 4, only if optional 3, account is fine 2 | No accounts (FR-11) |
| Interface language | Both, with a switch 9 | FR-18, NFR-05 |
| Likely to use the app (5 answers) | 4 out of 5: 3; 5 out of 5: 2 | Confirms the demand |

Figure 4.2 shows the answers to the six questions that led to design decisions.

![Figure 4.2: Survey answers behind the main design decisions (nine respondents)](figures/survey_bars.png)

**Figure 4.2:** Survey answers behind the main design decisions (nine respondents)

The survey settles four design decisions. First, eight of nine respondents want the system to suggest corrections and let them choose, so the correction module marks uncertain words and proposes corrections instead of changing the text itself. Second, five respondents would rather have recognition run on the phone without a connection. Running the models on the phone is outside the approved scope (constraint C3), so the system keeps the photograph and sends it when a connection returns, and on-phone recognition is recorded as future work. Third, most respondents prefer no account, so the system has none and keeps saved documents on the phone. Fourth, four of the five who were asked would accept sending photos only if they are deleted after processing. Respondents who chose to keep photos still have them on their own phones, so the server deletes each image as soon as its result is returned.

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

Some functions are outside the scope of this project and are recorded as Won't requirements. As the proposal sets out, these are handwriting authentication, writer identification, the layout analysis of complex documents such as tables and forms, and recognition of languages other than Amharic. The survey adds two: recognition on the phone without a connection, wanted by five respondents, and user accounts that keep documents in step across devices. Both are recorded as future work.

Keeping saved documents on the phone changes the proposal's plan to store documents in a server database (PostgreSQL). The change is recorded in the change log [TEAM: change log entry], and the database design in Section 4.7 covers the storage on the phone.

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
| NFR-08 | Privacy | The server keeps no copy of an uploaded image after its result is returned, and stores nothing that identifies the user. | Inspection of server storage after test requests | Must |
| NFR-09 | Security | All traffic between the application and the server uses HTTPS, and the server accepts only image files up to 10 MB. | Security tests in Section 3.8.7 | Must |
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

Figure 4.3 shows the use cases in UML 2.x notation. Each oval is one of the nine use cases and the line from the User shows who starts it. A dashed arrow marked «include» means that one use case always performs another: capturing a photo or choosing an image always leads to recognition. A dashed arrow marked «extend» means that a use case adds optional behaviour to another under a condition: retaking the photo happens only when the image is not good enough.

![Figure 4.3: Use case diagram of the system](figures/usecase.png)

**Figure 4.3:** Use case diagram of the system

### 4.4.3 Use Case Descriptions

Tables 4.7 to 4.15 describe the use cases. Each gives the actor, the conditions before and after, the main flow of steps, the alternative flows and the functional requirements it covers.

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
| Main flow | 1. The user chooses to save.<br>2. The application suggests a title, which the user may change.<br>3. The application stores the document on the phone with its title and creation date.<br>4. The application confirms that the document is saved. |
| Alternative flows | 3a. Saving fails: the application keeps the text on screen and shows an error. |
| Postconditions | The document appears in the list of saved documents. |
| Requirements | FR-11 |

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

[TO WRITE: from page photograph to corrected text, once the line-division method is decided]

## 4.6 Proposed System Architecture

### 4.6.1 Architectural Design Overview

The system follows a client-server architecture with a thin, stateless server. The Flutter application on the phone holds the user interface, the saved documents and the queue of photographs waiting for a connection. The FastAPI server holds the recognition model and the correction module, processes one image per request, and keeps nothing once the result is returned. Figure 4.7 shows the two sides and their layers.

![Figure 4.7: Layered architecture of the mobile application and the server](figures/arch_overview.png)

**Figure 4.7:** Layered architecture of the mobile application and the server

Two alternatives were considered. Running the models on the phone would allow recognition without a connection, which five survey respondents wanted, but it is outside the approved scope (constraint C3), and the models would have to be made small enough for phones of very different speeds. A server that also stores documents in user accounts would let users move between devices, but most respondents preferred no account, and it would keep users' text on the server. The chosen design keeps every saved document on the phone, leaves the server with no user data, and lets the group update the model on the server without releasing a new version of the application.

### 4.6.2 Mobile Application Architecture

The application is divided into three layers, as Figure 4.7 shows. The presentation layer contains the screens. The application layer contains the services that the screens call: sending images, holding them while offline, storing documents, exporting and switching language. The data layer is a SQLite database on the phone. Screens never call the server or the database directly; they go through the services, so each part can be tested with a stand-in, as the current recognition_service.dart already does with a fake recognition service. Table 4.16 lists the modules. The first three screens already exist in the repository (mobile/lib/screens); the others are added in FYP II.

**Table 4.16:** Modules of the mobile application

| Module | Responsibility | Requirements |
| --- | --- | --- |
| Capture and upload screen | Takes a photograph or opens the gallery; rotation, cropping and the image check | FR-01 to FR-04 |
| Review and edit screen | Shows the text with uncertain words highlighted and their suggestions; editing | FR-09, FR-10 |
| Documents screen | Lists, searches, opens, renames and deletes saved documents | FR-11 to FR-13 |
| Export screen | Chooses the format and hands the file or text to the phone | FR-14 |
| Settings screen | Switches the interface between Amharic and English | FR-18 |
| Recognition client | Sends the image to POST /recognize and reads the JSON result | FR-05, NFR-01, NFR-10 |
| Offline queue | Holds photographs while there is no connection and sends them when it returns | FR-15, NFR-07 |
| Document store | Saves, reads, searches and deletes documents in the SQLite database | FR-11 to FR-13, FR-16 |
| Export service | Creates .docx, .txt and PDF files and calls the phone's share function | FR-14 |
| Language resources | Amharic and English text for every screen, and an Ethiopic font | FR-18, NFR-05 |

### 4.6.3 Backend Service Architecture

The backend is a FastAPI application organized as the repository already lays it out: routes define the endpoints, services run the processing, and models define the request and response formats (backend/app/routes, services and models). Table 4.17 lists the endpoints. The recognition model is loaded once when the server starts, not for every request. An uploaded image is kept in memory or in a temporary file only while its request is processed, and is deleted before the response is sent (FR-17). No database is needed on the server, because it keeps no data between requests.

**Table 4.17:** Endpoints of the backend service

| Endpoint | Request | Response |
| --- | --- | --- |
| POST /recognize | One image file (JPEG or PNG, at most 10 MB) sent as a multipart form | JSON: the recognized lines, and for each word its text, whether it is uncertain and its suggested corrections; or an error message with its code |
| GET /health | None | JSON confirming that the service is running and the model is loaded |

The server rejects a file that is not an image or is larger than 10 MB before any processing (NFR-09). Each error response has a clear code and message, so the application can tell the user what went wrong and keep the photograph for another try (NFR-10).

### 4.6.4 Recognition and NLP Correction Pipeline

The pipeline service runs the stages in Table 4.18 for each request. Sections 4.8 and 4.9 give the design of each stage in detail.

**Table 4.18:** Stages of the recognition and correction pipeline

| Stage | Input | Output | Detail |
| --- | --- | --- | --- |
| Input check | Uploaded file | Accepted image or an error | Section 4.6.3 |
| Page preprocessing | Page photograph | Cleaned page image | Section 4.8.2 |
| Line division | Cleaned page image | Line images in reading order | Sections 4.5.3, 4.8.1 |
| Recognition | Each line image | Text with a confidence for each character | Sections 4.8.3, 4.8.5 |
| Correction | Recognized text and confidences | Uncertain words with suggested corrections | Section 4.9 |
| Response | Lines, words and suggestions | JSON result; the image is deleted | Section 4.6.3 |

### 4.6.5 System Component Interaction

Figure 4.8 shows the components of the system and how they depend on each other, in UML 2.x component diagram notation. A dashed arrow means that one component uses another. The recognition client on the phone and the API routes on the server meet at a single interface, the recognition API over HTTPS: the circle is the interface the server provides and the half circle is the application's use of it. All other interaction stays inside one side, so the application and the server can be developed and tested separately against this interface (Section 3.2.3).

![Figure 4.8: Component diagram of the system](figures/component.png)

**Figure 4.8:** Component diagram of the system

### 4.6.6 Deployment Architecture

Figure 4.9 shows where each part runs, in UML 2.x deployment diagram notation. The application and its SQLite database run on the user's phone. The backend runs in a Python environment with the Uvicorn web server, together with the trained model weights and the resources of the correction module. During development and testing the server is a team laptop on the same network as the test phones. Later, so that people outside the team can try the system, the same backend is moved to a free hosting service. The two devices communicate only over HTTPS, through Wi-Fi or mobile data. On the laptop, HTTPS uses a certificate made for testing.

![Figure 4.9: Deployment diagram of the system](figures/deployment.png)

**Figure 4.9:** Deployment diagram of the system

The models are trained separately on Google Colab (Section 3.5.4) and copied to the server as files, so training is not part of the deployed system.

## 4.7 Database Design

### 4.7.1 Database Design Overview

[TO WRITE]

### 4.7.2 Entity Relationship Diagram

[TO WRITE]

### 4.7.3 Database Tables and Relationships

[TO WRITE]

### 4.7.4 Data Dictionary

[TO WRITE]

## 4.8 Handwritten Text Recognition Model Design

### 4.8.1 Recognition Pipeline Architecture

[TO WRITE]

### 4.8.2 Image Input and Preprocessing Design

[TO WRITE]

### 4.8.3 CRNN+CTC Model Architecture

[TO WRITE: layer table, output shapes and parameter count, from the code that produces the reported results]

### 4.8.4 Proposed TrOCR Comparison Architecture

[TO WRITE]

### 4.8.5 Character Vocabulary and Output Representation

[TO WRITE]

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

[TO WRITE]

### 4.10.2 Image Capture and Upload Interface

[TO WRITE]

### 4.10.3 Recognition Results and Text Editing Interface

[TO WRITE]

### 4.10.4 Document Storage and Export Interface

[TO WRITE]

## 4.11 Security and Privacy Design

### 4.11.1 User Authentication and Access Control, if applicable

The system has no user accounts, because most survey respondents preferred not to create one (Section 4.3.1). No sign-in, passwords or personal profiles are stored. Saved documents stay on the user's phone, protected by the phone's own lock, and the server keeps nothing that is linked to a person.

### 4.11.2 Image and Document Storage Security

[TO WRITE]

### 4.11.3 Data Privacy and Protection

[TO WRITE]

## 4.12 Requirements-to-Design Traceability

[TO WRITE: table from each specific objective and functional requirement to the design elements that address it]

## References

[19] T. T. Chamisso, B. Guda, B. R. Adego, C. P. Sagbo, G. Z. Ashungafac, and A. Gueye, “Fidel: A large-scale sentence level Amharic OCR dataset (upanzi/fidel-dataset),” Hugging Face, 2025. [Online]. Available: https://huggingface.co/datasets/upanzi/fidel-dataset (accessed Dec. 10, 2026).

[20] M. K. Zewde, “AHLD-29k: A line-level Amharic handwritten text dataset (misiker/AHLD-29k),” Hugging Face, 2026. [Online]. Available: https://huggingface.co/datasets/misiker/AHLD-29k (accessed Dec. 10, 2026).
