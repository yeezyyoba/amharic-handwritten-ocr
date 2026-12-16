# Chapter 4: Requirements Analysis and Design

## 4.1 Introduction

This chapter states what the system must do and how it is designed. It responds to two specific objectives of the approved proposal: SO2, to gather and analyze the requirements, and SO3, to design the architecture, the database and the user interface. It also gives the design of the recognition model and the correction module, whose development and evaluation methods are described in Chapter 3.

Section 4.2 describes the system, its boundary and the people involved. Section 4.3 states the requirements, which the advisor approves at the requirements baseline before the design is finalized. Sections 4.4 and 4.5 model how users work with the system and how it processes an image. Sections 4.6 to 4.11 give the architecture, the database, the recognition model, the correction module, the user interface, and security and privacy. Section 4.12 traces each objective and requirement to the part of the design that meets it.

## 4.2 System Overview and Scope

### 4.2.1 Overview of the Proposed Mobile Application

The proposed system is a mobile application, supported by a server, that turns a photograph of handwritten Amharic text into corrected, editable digital text. The user photographs a page with the phone camera or chooses an existing image from the phone's gallery. The application sends the image to the server. The server prepares the image, divides the page into lines, recognizes each line with the CRNN+CTC model and passes the text through the NLP correction module. The application then shows the corrected text with the changed words marked. The user accepts or undoes each change, fixes any remaining errors, and saves the document or exports it.

The system covers handwritten Amharic written in the Ethiopic script, in lines on a page. As the proposal sets out, it does not cover the layout analysis of complex documents, handwriting authentication, writer identification, or languages other than Amharic. Recognition runs on the server, so a new image can be recognized only with an internet connection; documents that are already saved remain available without one (Section 3.7.4).

### 4.2.2 System Boundary and External Interfaces

Figure 4.1 shows the system and the external entities it exchanges data with, as a context diagram in data-flow diagram notation: the whole system is one process, drawn as a circle; each external entity is a rectangle; each arrow is a flow of data. Everything inside the circle belongs to the system: the mobile application, the backend service, the recognition model, the correction module, the database and the file storage on the server. The datasets and the training of the models lie outside the running system. The models are trained separately, as described in Chapter 3, and are installed on the server as files.

![Figure 4.1: Context diagram of the system](figures/context.png)

**Figure 4.1:** Context diagram of the system

Table 4.1 lists the external interfaces. The connection between the application and the server is internal to the system and is specified with the architecture in Section 4.6.5.

**Table 4.1:** External interfaces of the system

| Interface | Direction | What passes and how |
| --- | --- | --- |
| User | Both ways | Touch input on the phone screen; text shown in a font that displays Ethiopic characters |
| Phone camera | Into the system | A photograph taken through the operating system's camera interface |
| Photo gallery | Into the system | An existing image chosen through the operating system's image picker |
| Phone storage and other apps | Out of the system | Exported files saved on the phone, and text shared to other apps through the operating system's share function; export formats [TEAM: export formats] |
| Server host | Not a data flow | The machine or service that runs the backend: [TEAM: where the backend will run] |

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

An actor is a role that interacts with the system from outside. All user groups use the same functions, so they form one primary actor, the **User**. The differences between the groups, such as the documents they handle or how often they have an internet connection, appear as requirements and not as separate actors. The server, the recognition model and the correction module are parts of the system, so they are not actors. If user accounts are kept, an **Administrator** actor manages them: [TEAM: decision on user accounts]. The actors and their use cases are described in Section 4.4.

## 4.3 Requirements Analysis

### 4.3.1 Requirements Gathering Results

**Analysis of existing applications.** The group's test of four tools on 23 November 2026 (Section 2.7.1 and its appendix) showed that printed Amharic is already served: three of the four tools gave readable text from a printed page. None gave usable text from the same paragraph written by hand. OCR.space matched only the beginning, and Google Drive returned characters from another script. Even the closest printed result differed from the page in punctuation and word spacing, so output has to be checked before use. Only Ethio OCR worked without an internet connection. These findings point to three needs: recognition built for handwriting, a review and edit step before the text is saved, and defined behaviour when there is no connection.

**Survey, interviews and observation.** [TEAM: results to be written from the survey, interviews and observation (Section 3.3), once the ethical approval question is settled]

### 4.3.2 Functional Requirements

[TO WRITE: functional requirements FR-01 onwards, each with priority, source and objective, finalized after the survey results]

### 4.3.3 Non-Functional Requirements

[TO WRITE: non-functional requirements NFR-01 onwards, each with a measurable target, once the target numbers are agreed]

### 4.3.4 System Constraints and Assumptions

A constraint is a fixed condition that the design must respect. An assumption is something the design takes to be true about its users and their documents. Table 4.3 lists both and the effect of each on the design.

**Table 4.3:** Constraints and assumptions, and their effect on the design

| ID | Constraint or assumption | Effect on the design |
| --- | --- | --- |
| C1 | The training data are images of single lines (Fidel and AHL-D 29K). | A page is divided into lines before recognition (Sections 4.5.3 and 4.8.1). |
| C2 | The training data contain Amharic only. | The system recognizes Amharic only and makes no claim about other languages. |
| C3 | Recognition runs on the server, as the proposal states. | Recognizing a new image needs a connection; without one, captured images wait and are sent later (Section 3.7.4). |
| C4 | Training uses the free Google Colab GPU, with a limit of 3 GPU-hours per run (Section 3.5.4). | The recognition model must train within this limit; TrOCR remains a comparison only. |
| C5 | Both datasets are licensed for non-commercial use only (Section 3.4.1). | The system is built for academic, non-commercial use; distribution of the trained models is checked against the licences. |
| C6 | The project has four members and two semesters. | The minimum scope is CRNN+CTC, correction and the application (risk R3); requirements are ranked by priority (Section 4.3.5). |
| C7 | Data from people may be collected only after ethical approval (guideline 15.4). | Requirements from users come after approval; answers are stored without names or contact details. |
| C8 | The group's test phones are Android phones (Table 3.6). | The application avoids features that work on one platform only; iOS testing depends on access to a device. |
| A1 | Users photograph pages in reasonable light and in focus, with the page filling most of the photograph. | The application guides the capture and lets the user retake a photograph. |
| A2 | The text is written in horizontal lines, without tables, columns or drawings. | Line division handles single-column text; complex layouts are out of scope. |
| A3 | Users have a smartphone with a camera and at least occasional internet access. | Recognition on the server, with images held on the phone until a connection is available. |
| A4 | Users read the result before using it, because correction reduces errors but does not remove them all (proposal). | The review and edit step comes before saving and exporting, and the changed words are marked. |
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

[TO WRITE: actors with their goals]

### 4.4.2 Use Case Diagram

[TO WRITE: UML use case diagram]

### 4.4.3 Use Case Descriptions

[TO WRITE: one description per use case: identifier, actors, preconditions, main flow, alternative flows, postconditions and related requirements]

## 4.5 System Process Modeling

### 4.5.1 System Activity Diagrams

[TO WRITE: activity diagram of the main flow: capture, recognize, review, save or export]

### 4.5.2 Sequence Diagrams for Major System Activities

[TO WRITE: sequence diagram for a recognition request, and for save and export]

### 4.5.3 Handwritten Image Recognition Workflow

[TO WRITE: from page photograph to corrected text, once the line-division method is decided]

## 4.6 Proposed System Architecture

### 4.6.1 Architectural Design Overview

[TO WRITE]

### 4.6.2 Mobile Application Architecture

[TO WRITE]

### 4.6.3 Backend Service Architecture

[TO WRITE]

### 4.6.4 Recognition and NLP Correction Pipeline

[TO WRITE]

### 4.6.5 System Component Interaction

[TO WRITE]

### 4.6.6 Deployment Architecture

[TO WRITE: after the hosting decision]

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

[TO WRITE: if user accounts are kept]

### 4.11.2 Image and Document Storage Security

[TO WRITE]

### 4.11.3 Data Privacy and Protection

[TO WRITE]

## 4.12 Requirements-to-Design Traceability

[TO WRITE: table from each specific objective and functional requirement to the design elements that address it]

## References

[19] T. T. Chamisso, B. Guda, B. R. Adego, C. P. Sagbo, G. Z. Ashungafac, and A. Gueye, “Fidel: A large-scale sentence level Amharic OCR dataset (upanzi/fidel-dataset),” Hugging Face, 2025. [Online]. Available: https://huggingface.co/datasets/upanzi/fidel-dataset (accessed Dec. 10, 2026).

[20] M. K. Zewde, “AHLD-29k: A line-level Amharic handwritten text dataset (misiker/AHLD-29k),” Hugging Face, 2026. [Online]. Available: https://huggingface.co/datasets/misiker/AHLD-29k (accessed Dec. 10, 2026).
