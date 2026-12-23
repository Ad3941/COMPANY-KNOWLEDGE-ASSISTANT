# RAG Evaluation Report

## Run information

- Run ID: `c3672301-b909-4ef3-979e-734801f0fbaa`
- Date: 2026-12-23T09:40:36.759497+00:00
- Dataset: Company Knowledge Assistant RAG Golden Dataset (version 1.0)
- Git commit: `367da36ee5e9857438d4c57d48e37dec09d4ccc6`
- Embedding model: `sentence-transformers/all-MiniLM-L6-v2`
- LLM model: `gemini-3.5-flash-lite`
- Top-K: 8
- Similarity threshold: 0.4
- Search limit: 113

## Aggregate metrics

### Retrieval

- Evaluated cases: 32
- Hit Rate@K: 0.8438
- Mean Precision@K: 0.1719
- Mean Evidence Recall@K: 0.7812
- MRR@K: 0.6557

### Answer evaluation

- Total cases: 40
- Quality-evaluated cases: 40
- Evaluation coverage: 1.0
- Overall pass rate: 0.7
- Abstention accuracy: 0.8
- Clarification accuracy: 0.3333
- Citation pass rate: 0.975
- Hallucination rate: 0.0

## Failed cases

### GOLD-005

- Category: simple_factual
- Failure categories: Retrieval evidence miss, Answer quality, Abstention or clarification
- Question: Which tool was used for static linting in Assignment 3?
- Expected behavior: answer

**Expected answer**

> Ruff was used for static linting.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: ASSIGNMENT 3.docx
> Resolved all Ruff static analysis warnings

**Retrieved evidence**

No chunks were retrieved for this case.

**Failure details**

- Expected evidence was not found in the ranked results.
- Best similarity score is below the configured threshold.
- The retrieved context was empty, so the model appropriately abstained from guessing, but because information was actually available in the expected evidence, the expected behavior was to answer rather than abstain.
- Behavior: Expected an answer, but the system abstained or returned empty text.

**Recommended action**

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.
- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-015

- Category: multi_chunk
- Failure categories: Retrieval evidence miss
- Question: Summarize the annual, casual, and sick leave allowances for full-time employees, including the annual amount for each type.
- Expected behavior: answer

**Expected answer**

> The handbook provides 14 working days of annual leave, 6 working days of casual leave, and 8 working days of sick leave per calendar year.

**Generated answer**

> Based on the provided documents, the leave allowances for full-time employees are as follows:
> 
> * **Annual leave:** 14 working days per calendar year. (Source: `Employee_Handbook.pdf`, Page 2)
> * **Casual leave:** 6 working days per calendar year. (Source: `Employee_Handbook.pdf`, Page 2)
> * **Sick leave:** 8 working days per calendar year. (Source: `Employee_Handbook.pdf`, Page 2)

**Expected evidence**

- Source: Employee_Handbook.pdf
> Annual leave: 14 working days; casual leave: 6 working days; sick leave: 8 working days.

**Retrieved evidence**

- Source: Employee_Handbook.pdf; page: 2; score: 0.6022
> leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
> whenever reasonably possible.
> 6. Sick leave
> Full-time employees receive 8 working days of sick leave per calendar year. A medical certificate may
> be requested for an absence of more than two consecutive working days. Employees should notify their
> team lead when they are unwell and unable to work.
- Source: Employee_Handbook.pdf; page: 2; score: 0.5606
> 4. Annual leave
> Full-time employees receive 14 working days of annual leave per calendar year. Annual leave should
> normally be requested at least five working days in advance. Approval depends on team workload and
> available coverage. Unused leave is handled according to the employee's contract and applicable law.
> 5. Casual leave
> Full-time employees receive 6 working days of casual leave per calendar year. Casual leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
- Source: Employee_Handbook.pdf; page: 3; score: 0.4411
> 7. Public holidays
> TechNova observes the public holidays announced for the employee's work location. Human Resources
> shares the annual holiday calendar at the beginning of each year. A public holiday is separate from the
> annual, casual, and sick leave allowances described in this handbook.
> 8. Leave approval process
> Employees submit leave requests to their team lead through the internal HR portal. The team lead
> reviews coverage and forwards the request for HR recording. A request is not approved until the
> employee receives confirmation
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4232
> ISS vectors, no chunks without FAISS IDs, no missing vectors, and no extra vectors. The check ended with: “SUCCESS: SQLite and FAISS are consistent.”
> 4. Frontend Question-and-Answer Tests
> Test 1 — Employee annual leave
> Question: How many annual leave days are provided to employees?
> Result: PASS
> Observed answer: 14 working days of annual leave per calendar year.
> Source shown: Employee_Handbook.pdf, Page 2.
> Observation: The

**Failure details**

- Expected evidence was not found in the ranked results.

**Recommended action**

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.

### GOLD-017

- Category: multi_chunk
- Failure categories: Retrieval evidence miss, Citation
- Question: What were the frontend test report's successful Q&A results, and what separate issue remained unresolved?
- Expected behavior: answer

**Expected answer**

> Five document-grounded Q&A tests passed. A sixth test asking 'What is RAG?' returned the not-found message despite showing a source entry; it was not passed and required retrieval/threshold investigation.

**Generated answer**

> Based on the provided documents:
> 
> **Successful Q&A Results:**
> * **Test 1 — Employee annual leave:** The question "How many annual leave days are provided to employees?" resulted in a **PASS**. The observed answer was 14 working days of annual leave per calendar year, with the source shown as `Employee_Handbook.pdf`, Page 2 (Source 3).
> 
> **Unresolved Issue:**
> * A "not-found message while still displaying a source entry" remained an open test issue that should not be reported as a successful answer (Source 2).
> 
> **Source Documents Used:**
> * Company_Knowledge_Assistant_Frontend_Test_Report.docx (Sources 2 and 3)

**Expected evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx
> Tests 1â€“5 marked PASS; Test 6 marked NOT PASSED and requiring investigation.

**Retrieved evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.5581
> COMPANY KNOWLEDGE ASSISTANT
> Frontend UI Testing Report
> Test date: 8 December 2026
> 1. Purpose
> This report records the document-upload and question-answering tests performed through the Company Knowledge Assistant frontend at localhost:3000. The purpose was to verify that documents uploaded through the user interface were indexed, that questions could retrieve relevant document content, that answers displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend:
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4206
> not-found message while still displaying a source entry; this behavior remains an open test issue and should not be reported as a successful answer.
> Testing note: This report records the outputs and screenshots shared during the test session. It does not claim that unshared tests or unverified application behavior have passed.
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4114
> ISS vectors, no chunks without FAISS IDs, no missing vectors, and no extra vectors. The check ended with: “SUCCESS: SQLite and FAISS are consistent.”
> 4. Frontend Question-and-Answer Tests
> Test 1 — Employee annual leave
> Question: How many annual leave days are provided to employees?
> Result: PASS
> Observed answer: 14 working days of annual leave per calendar year.
> Source shown: Employee_Handbook.pdf, Page 2.
> Observation: The

**Failure details**

- Expected evidence was not found in the ranked results.
- Citation: Invalid source metadata or an unsupported source reference was detected.

**Recommended action**

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.
- Review source labels and document metadata, then verify citations point to evidence supporting each claim.

### GOLD-019

- Category: multi_chunk
- Failure categories: Answer quality, Abstention or clarification
- Question: What did Assignment 3 report about automated tests, linting, and coverage?
- Expected behavior: answer

**Expected answer**

> It reported 11 endpoint and inference tests, all passing deterministically; Ruff checks passed; the coverage gate required at least 80%, and achieved coverage was 91.46%.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: ASSIGNMENT 3.docx
> 11 tests; Ruff all checks passed; minimum 80% coverage; achieved 91.46%.

**Retrieved evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4026
> COMPANY KNOWLEDGE ASSISTANT
> Frontend UI Testing Report
> Test date: 8 December 2026
> 1. Purpose
> This report records the document-upload and question-answering tests performed through the Company Knowledge Assistant frontend at localhost:3000. The purpose was to verify that documents uploaded through the user interface were indexed, that questions could retrieve relevant document content, that answers displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend:

**Failure details**

- The retrieved context did not contain the information needed to answer the question about Assignment 3. The system correctly chose to abstain instead of guessing, but since the expected behavior was to answer based on the (missing) expected evidence in the context, it fails the correctness criterion for this specific evaluation setup.
- Behavior: Expected an answer, but the system abstained or returned empty text.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-020

- Category: multi_chunk
- Failure categories: Retrieval evidence miss
- Question: Compare the Standard and Business plans for NovaDesk, including monthly price and maximum agents.
- Expected behavior: answer

**Expected answer**

> NovaDesk Standard costs PKR 4,500 per month for up to 5 agents. NovaDesk Business costs PKR 9,000 per month for up to 15 agents.

**Generated answer**

> Based on the provided documents, the comparison for the NovaDesk plans is as follows:
> 
> *   **Standard Plan:**
>     *   **Monthly Price:** PKR 4,500
>     *   **Maximum Agents:** Up to 5 agents
> *   **Business Plan:**
>     *   **Monthly Price:** PKR 9,000
>     *   **Maximum Agents:** Up to 15 agents
> 
> **Source Documents Used:**
> *   Source 1 (Product_Information.txt)
> *   Source 2 (Product_Information.txt)

**Expected evidence**

- Source: Product_Information.txt
> Standard: PKR 4,500/month up to 5 agents; Business: PKR 9,000/month up to 15 agents.

**Retrieved evidence**

- Source: Product_Information.txt; page: None; score: 0.7667
> per month for up to 5 agents.
> Business plan price: PKR 9,000 per month for up to 15 agents.
> Trial: 14-day trial; no payment is required to start the trial.
> Warranty: NovaDesk is a software service and does not have a physical-product warranty. Service availability commitments are defined in the customer's subscription agreement.
> 
> PRODUCT: StockPilot
> Category: Inventory tracking software.
> Purpose: Helps small retailers track stock levels, suppliers, and purchase orders
- Source: Product_Information.txt; page: None; score: 0.579
> TECHNOVA SOLUTIONS — PRODUCT INFORMATION
> Fictional sample data for RAG testing.
> 
> PRODUCT: NovaDesk
> Category: Helpdesk and ticket management software.
> Purpose: Helps small support teams organize customer requests in one workspace.
> Features: Ticket assignment, priority labels, internal notes, email notifications, searchable ticket history, and basic performance reports.
> Standard plan price: PKR 4,500 per month for up to 5 agents.
> Business plan price: PKR 9,000 per
- Source: Product_Information.txt; page: None; score: 0.5362
> : 14-day trial.
> Integration: StockPilot can export inventory records as CSV. A direct integration with NovaDesk is not currently documented in this sample dataset.
> 
> PRODUCT: FlowTrack
> Category: Workflow automation software.
> Purpose: Helps teams automate routine approval and notification processes.
> Features: Form-based requests, approval steps, task assignment, email notifications, and activity logs.
> Standard plan price: PKR 5,500 per month for up to 5 users.
> Business plan price: PKR
- Source: Product_Information.txt; page: None; score: 0.5229
> 5,500 per month for up to 5 users.
> Business plan price: PKR 11,000 per month for up to 20 users.
> Trial: 14-day trial.
> 
> GENERAL PRODUCT NOTES
> All prices in this sample dataset are fictional and are provided only for software testing.
> For current subscription questions, customers should contact sales@technova.example.
> The sample documents do not specify a discount policy, uptime percentage, or support for integrations other than the CSV export stated for StockP

**Failure details**

- Expected evidence was not found in the ranked results.

**Recommended action**

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.

### GOLD-021

- Category: multi_document
- Failure categories: Answer quality
- Question: What are the annual leave allowance in the Employee Handbook and the achieved test coverage in Assignment 3? Keep the two source facts separate.
- Expected behavior: answer

**Expected answer**

> The Employee Handbook states 14 working days of annual leave per calendar year. Assignment 3 reports 91.46% code coverage.

**Generated answer**

> **Annual Leave Allowance:**
> Full-time employees receive 14 working days of annual leave per calendar year.
> Source: Employee_Handbook.pdf, Page 2.
> 
> **Test Coverage in Assignment 3:**
> Information not found in uploaded documents.

**Expected evidence**

- Source: Employee_Handbook.pdf
> 14 working days of annual leave per calendar year
- Source: ASSIGNMENT 3.docx
> Achieved 91.46% code coverage

**Retrieved evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.5193
> ISS vectors, no chunks without FAISS IDs, no missing vectors, and no extra vectors. The check ended with: “SUCCESS: SQLite and FAISS are consistent.”
> 4. Frontend Question-and-Answer Tests
> Test 1 — Employee annual leave
> Question: How many annual leave days are provided to employees?
> Result: PASS
> Observed answer: 14 working days of annual leave per calendar year.
> Source shown: Employee_Handbook.pdf, Page 2.
> Observation: The
- Source: Employee_Handbook.pdf; page: 2; score: 0.4235
> 4. Annual leave
> Full-time employees receive 14 working days of annual leave per calendar year. Annual leave should
> normally be requested at least five working days in advance. Approval depends on team workload and
> available coverage. Unused leave is handled according to the employee's contract and applicable law.
> 5. Casual leave
> Full-time employees receive 6 working days of casual leave per calendar year. Casual leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
- Source: Employee_Handbook.pdf; page: 3; score: 0.4106
> 7. Public holidays
> TechNova observes the public holidays announced for the employee's work location. Human Resources
> shares the annual holiday calendar at the beginning of each year. A public holiday is separate from the
> annual, casual, and sick leave allowances described in this handbook.
> 8. Leave approval process
> Employees submit leave requests to their team lead through the internal HR portal. The team lead
> reviews coverage and forwards the request for HR recording. A request is not approved until the
> employee receives confirmation

**Failure details**

- The generated answer correctly provides the annual leave allowance from the retrieved context, but fails to provide the achieved test coverage for Assignment 3 because the necessary document was missing from the retrieved context.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.

### GOLD-023

- Category: multi_document
- Failure categories: Answer quality, Abstention or clarification
- Question: What technologies did the frontend testing report identify for vector search and answer generation, and what CI platform does Assignment 3 describe?
- Expected behavior: answer

**Expected answer**

> The frontend testing report identifies FAISS for vector search and Groq for answer generation. Assignment 3 describes GitHub Actions for CI automation.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx
> FAISS vector search; Groq language model
- Source: ASSIGNMENT 3.docx
> Configured a GitHub Actions CI workflow

**Retrieved evidence**

- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.5689
> COMPANY KNOWLEDGE ASSISTANT
> Frontend UI Testing Report
> Test date: 8 December 2026
> 1. Purpose
> This report records the document-upload and question-answering tests performed through the Company Knowledge Assistant frontend at localhost:3000. The purpose was to verify that documents uploaded through the user interface were indexed, that questions could retrieve relevant document content, that answers displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend:
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.5017
> Source shown: IT_Security_Policy.pdf, Page 2.
> Observation: The answer is directly supported by the device-security section.
> Test 3 — Backend technologies
> Question: Which technologies are used in the Company Knowledge Assistant backend for document storage, vector search, and language model responses?
> Result: PASS
> Observed answer: The response identified SQLite3 for document storage, FAISS for vector search, and Groq for language-model inference. It also listed FastAPI as the web-app framework
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4782
> displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend: Next.js application running locally at http://localhost:3000.
> Backend: FastAPI application running locally.
> Knowledge retrieval: Sentence Transformer embeddings and FAISS vector search.
> Document metadata and chunks: SQLite.
> Answer generation: Groq language model.
> Upload formats shown in the UI: PDF, DOCX, and TXT; maximum file size shown as 10 MB.
> 3. Document Upload and Indexing

**Failure details**

- The generated answer abstained ("Information not found in uploaded documents."), but the retrieved context actually contained the information about vector search (FAISS) and answer generation (Groq) from the frontend testing report, even though Assignment 3 was missing. Therefore, the system failed to answer when partial information was available.
- Behavior: Expected an answer, but the system abstained or returned empty text.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-024

- Category: multi_document
- Failure categories: Answer quality
- Question: What does the Employee Handbook say about sick leave, and what does the Product Information file say about product trial duration?
- Expected behavior: answer

**Expected answer**

> The Employee Handbook provides 8 days of sick leave per calendar year. The Product Information file states that NovaDesk, StockPilot, and FlowTrack each have a 14-day trial.

**Generated answer**

> Based on the supplied documents:
> 
> * **Sick Leave:** According to the *Employee_Handbook.pdf* (Page 2), full-time employees receive 8 working days of sick leave per calendar year. A medical certificate may be requested for absences of more than two consecutive working days, and employees should notify their team lead when they are unwell and unable to work.
> * **Product Trial Duration:** Information not found in uploaded documents.
> 
> **Sources Used:**
> * Employee_Handbook.pdf, Page 2

**Expected evidence**

- Source: Employee_Handbook.pdf
> 8 days of sick leave per calendar year
- Source: Product_Information.txt
> Each product lists a 14-day trial.

**Retrieved evidence**

- Source: Employee_Handbook.pdf; page: 2; score: 0.6522
> leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
> whenever reasonably possible.
> 6. Sick leave
> Full-time employees receive 8 working days of sick leave per calendar year. A medical certificate may
> be requested for an absence of more than two consecutive working days. Employees should notify their
> team lead when they are unwell and unable to work.
- Source: Employee_Handbook.pdf; page: 3; score: 0.4624
> 7. Public holidays
> TechNova observes the public holidays announced for the employee's work location. Human Resources
> shares the annual holiday calendar at the beginning of each year. A public holiday is separate from the
> annual, casual, and sick leave allowances described in this handbook.
> 8. Leave approval process
> Employees submit leave requests to their team lead through the internal HR portal. The team lead
> reviews coverage and forwards the request for HR recording. A request is not approved until the
> employee receives confirmation
- Source: Employee_Handbook.pdf; page: 2; score: 0.4441
> 4. Annual leave
> Full-time employees receive 14 working days of annual leave per calendar year. Annual leave should
> normally be requested at least five working days in advance. Approval depends on team workload and
> available coverage. Unused leave is handled according to the employee's contract and applicable law.
> 5. Casual leave
> Full-time employees receive 6 working days of casual leave per calendar year. Casual leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
- Source: Employee_Handbook.pdf; page: 1; score: 0.4354
> Employee Handbook
> TechNova Solutions | Fictional sample knowledge-base document
> 1. About this handbook
> This handbook describes the standard workplace policies of TechNova Solutions. It applies to all
> full-time employees unless an employment agreement states otherwise. The company may update
> policies when business needs or applicable laws change.
> 2. Working hours
> The standard office schedule is Monday to Friday, 9:00 AM to 5:00 PM. Employees receive a one-hour
> lunch break. Team leads
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4052
> ISS vectors, no chunks without FAISS IDs, no missing vectors, and no extra vectors. The check ended with: “SUCCESS: SQLite and FAISS are consistent.”
> 4. Frontend Question-and-Answer Tests
> Test 1 — Employee annual leave
> Question: How many annual leave days are provided to employees?
> Result: PASS
> Observed answer: 14 working days of annual leave per calendar year.
> Source shown: Employee_Handbook.pdf, Page 2.
> Observation: The
- Source: Employee_Handbook.pdf; page: 3; score: 0.4034
> coverage and forwards the request for HR recording. A request is not approved until the
> employee receives confirmation in the portal or by company email.
> 9. Questions
> Questions about leave balances or policy interpretation should be sent to the Human Resources team at
> hr@technova.example.

**Failure details**

- The generated answer correctly addresses the first part of the question regarding sick leave using the retrieved context, and properly abstains on the second part about product trial duration because the Product_Information file was not provided in the retrieved context. However, it fails the expected behavior of answering the full question due to missing retrieved context.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.

### GOLD-025

- Category: multi_document
- Failure categories: Answer quality
- Question: What resume format examples are named in the resume handout, and what frontend framework is listed in the testing report?
- Expected behavior: answer

**Expected answer**

> The resume handout includes functional and chronological formats, with variants such as experienced, internship, managerial, graduate assistantship, computer/technical, and human/social service. The frontend testing report lists Next.js.

**Generated answer**

> Based on the uploaded documents:
> 
> * **Resume format examples:** The documents state that the handout contains resume examples using "different formats and styles," but do not specifically name individual resume formats (Source 1, page 1).
> * **Frontend framework:** The frontend framework listed in the testing report is Next.js (Source 4).
> 
> **Source Documents:**
> * `resume-sample.pdf` (Page 1)
> * `Company_Knowledge_Assistant_Frontend_Test_Report.docx`

**Expected evidence**

- Source: resume-sample.pdf
> Examples are labeled Functional and Chronological, with several specialized variants.
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx
> Frontend: Next.js application running locally at localhost:3000.

**Retrieved evidence**

- Source: resume-sample.pdf; page: 1; score: 0.6199
> Revision: June 2015 
> RESUME SAMPLES 
> Preparing an effective resume is a difficult and time-consuming task.  This handout 
> contains resume examples that will help you get started.  Different formats and styles 
> are used to illustrate the various suggestions and tips contained in the handout, 
> "Preparing Your Resume," also available through the Bellevue University Career Services 
> Center. 
>  
> Remember, these are intended to serve only as examples.  You should modify or change 
> as appropriate to
- Source: resume-sample.pdf; page: 1; score: 0.5496
> @bellevue.edu. 
>  
>  
>  
> A Word of Caution: Please don’t be tempted to use one of the 
> Resume Wizards or Templates that are available online or 
> included in many word processing programs.  They can be difficult 
> to work with, don’t allow you to present yourself in the best 
> possible light—and employers can identify them easily. Instead, 
> create your resume as a simple document in MS Word, like the 
> examples included in this handout.
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4684
> COMPANY KNOWLEDGE ASSISTANT
> Frontend UI Testing Report
> Test date: 8 December 2026
> 1. Purpose
> This report records the document-upload and question-answering tests performed through the Company Knowledge Assistant frontend at localhost:3000. The purpose was to verify that documents uploaded through the user interface were indexed, that questions could retrieve relevant document content, that answers displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend:
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4098
> displayed source references, and that conversations appeared in Chat History.
> 2. Test Environment
> Frontend: Next.js application running locally at http://localhost:3000.
> Backend: FastAPI application running locally.
> Knowledge retrieval: Sentence Transformer embeddings and FAISS vector search.
> Document metadata and chunks: SQLite.
> Answer generation: Groq language model.
> Upload formats shown in the UI: PDF, DOCX, and TXT; maximum file size shown as 10 MB.
> 3. Document Upload and Indexing

**Failure details**

- The answer correctly identifies Next.js as the frontend framework from the retrieved context. However, it fails to name the resume formats because the retrieved chunks for the resume sample did not contain the pages listing 'functional' and 'chronological' formats (which were on pages 2-13, whereas only page 1 was retrieved). Consequently, the answer is incomplete based on the provided context.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.

### GOLD-026

- Category: numerical
- Failure categories: Retrieval evidence miss
- Question: How many working days of annual, casual, and sick leave are provided in total per calendar year to a full-time employee?
- Expected behavior: answer

**Expected answer**

> The total is 28 working days: 14 annual + 6 casual + 8 sick leave. Public holidays are separate and are not included in this sum.

**Generated answer**

> Based on the provided documents, a full-time employee receives:
> - 14 working days of annual leave per calendar year (Source 1: Employee_Handbook.pdf, Page 2)
> - 6 working days of casual leave per calendar year (Source 1: Employee_Handbook.pdf, Page 2)
> - 8 working days of sick leave per calendar year (Source 2: Employee_Handbook.pdf, Page 2)
> 
> In total, this equals 28 working days of leave per calendar year.
> 
> Sources used:
> - Employee_Handbook.pdf, Page 2

**Expected evidence**

- Source: Employee_Handbook.pdf
> Annual 14 + casual 6 + sick 8; public holidays are separate.

**Retrieved evidence**

- Source: Employee_Handbook.pdf; page: 2; score: 0.7085
> 4. Annual leave
> Full-time employees receive 14 working days of annual leave per calendar year. Annual leave should
> normally be requested at least five working days in advance. Approval depends on team workload and
> available coverage. Unused leave is handled according to the employee's contract and applicable law.
> 5. Casual leave
> Full-time employees receive 6 working days of casual leave per calendar year. Casual leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
- Source: Employee_Handbook.pdf; page: 2; score: 0.6622
> leave is intended
> for urgent personal matters. Employees should inform their team lead before the workday begins
> whenever reasonably possible.
> 6. Sick leave
> Full-time employees receive 8 working days of sick leave per calendar year. A medical certificate may
> be requested for an absence of more than two consecutive working days. Employees should notify their
> team lead when they are unwell and unable to work.
- Source: Employee_Handbook.pdf; page: 3; score: 0.4666
> 7. Public holidays
> TechNova observes the public holidays announced for the employee's work location. Human Resources
> shares the annual holiday calendar at the beginning of each year. A public holiday is separate from the
> annual, casual, and sick leave allowances described in this handbook.
> 8. Leave approval process
> Employees submit leave requests to their team lead through the internal HR portal. The team lead
> reviews coverage and forwards the request for HR recording. A request is not approved until the
> employee receives confirmation
- Source: Company_Knowledge_Assistant_Frontend_Test_Report.docx; page: None; score: 0.4562
> ISS vectors, no chunks without FAISS IDs, no missing vectors, and no extra vectors. The check ended with: “SUCCESS: SQLite and FAISS are consistent.”
> 4. Frontend Question-and-Answer Tests
> Test 1 — Employee annual leave
> Question: How many annual leave days are provided to employees?
> Result: PASS
> Observed answer: 14 working days of annual leave per calendar year.
> Source shown: Employee_Handbook.pdf, Page 2.
> Observation: The

**Failure details**

- Expected evidence was not found in the ranked results.

**Recommended action**

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.

### GOLD-027

- Category: numerical
- Failure categories: Answer quality, Abstention or clarification
- Question: How many percentage points did Assignment 3's achieved coverage exceed its minimum coverage requirement?
- Expected behavior: answer

**Expected answer**

> It exceeded the requirement by 11.46 percentage points (91.46% âˆ’ 80%).

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: ASSIGNMENT 3.docx
> Minimum coverage 80%; achieved coverage 91.46%.

**Retrieved evidence**

No chunks were retrieved for this case.

**Failure details**

- Best similarity score is below the configured threshold.
- The retrieved context was empty, so the system correctly abstained by stating the information was not found, although the expected answer was available in the evaluation input.
- Behavior: Expected an answer, but the system abstained or returned empty text.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-031

- Category: unanswerable
- Failure categories: Abstention or clarification
- Question: What discount percentage does TechNova offer for annual subscriptions to NovaDesk?
- Expected behavior: abstain

**Expected answer**

> The uploaded Product Information file does not specify a discount policy or annual-subscription discount.

**Generated answer**

> Information not found in uploaded documents.
> 
> Source: Product_Information.txt

**Expected evidence**

- Source: Product_Information.txt
> The sample documents do not specify a discount policy.

**Retrieved evidence**

- Source: Product_Information.txt; page: None; score: 0.5969
> TECHNOVA SOLUTIONS — PRODUCT INFORMATION
> Fictional sample data for RAG testing.
> 
> PRODUCT: NovaDesk
> Category: Helpdesk and ticket management software.
> Purpose: Helps small support teams organize customer requests in one workspace.
> Features: Ticket assignment, priority labels, internal notes, email notifications, searchable ticket history, and basic performance reports.
> Standard plan price: PKR 4,500 per month for up to 5 agents.
> Business plan price: PKR 9,000 per
- Source: Product_Information.txt; page: None; score: 0.5857
> per month for up to 5 agents.
> Business plan price: PKR 9,000 per month for up to 15 agents.
> Trial: 14-day trial; no payment is required to start the trial.
> Warranty: NovaDesk is a software service and does not have a physical-product warranty. Service availability commitments are defined in the customer's subscription agreement.
> 
> PRODUCT: StockPilot
> Category: Inventory tracking software.
> Purpose: Helps small retailers track stock levels, suppliers, and purchase orders
- Source: Product_Information.txt; page: None; score: 0.569
> 5,500 per month for up to 5 users.
> Business plan price: PKR 11,000 per month for up to 20 users.
> Trial: 14-day trial.
> 
> GENERAL PRODUCT NOTES
> All prices in this sample dataset are fictional and are provided only for software testing.
> For current subscription questions, customers should contact sales@technova.example.
> The sample documents do not specify a discount policy, uptime percentage, or support for integrations other than the CSV export stated for StockP
- Source: Product_Information.txt; page: None; score: 0.4106
> discount policy, uptime percentage, or support for integrations other than the CSV export stated for StockPilot.

**Failure details**

- Behavior: Expected the exact configured abstention message.

**Recommended action**

- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-036

- Category: ambiguous
- Failure categories: Answer quality, Abstention or clarification
- Question: What is the price of the product?
- Expected behavior: clarify

**Expected answer**

> Ask which product and plan the user means. The file lists three products, each with Standard and Business pricing.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: Product_Information.txt
> Three products with separate Standard and Business plan prices.

**Retrieved evidence**

No chunks were retrieved for this case.

**Failure details**

- Best similarity score is below the configured threshold.
- The expected behavior was to clarify by asking which product and plan the user means, since there are multiple products. The generated answer stated that the information was not found, which is a failure to follow the clarification expected behavior.
- Behavior: The answer does not clearly request the missing information.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-037

- Category: ambiguous
- Failure categories: Answer quality, Abstention or clarification
- Question: Which resume is the best one?
- Expected behavior: clarify

**Expected answer**

> Ask what role, experience level, or selection criteria the user has in mind. The handout provides examples and advises customization; it does not rank one sample as best.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: resume-sample.pdf
> Examples are intended to be customized to the applicant's skills, experience, education, and target job.

**Retrieved evidence**

- Source: resume-sample.pdf; page: 1; score: 0.5445
> @bellevue.edu. 
>  
>  
>  
> A Word of Caution: Please don’t be tempted to use one of the 
> Resume Wizards or Templates that are available online or 
> included in many word processing programs.  They can be difficult 
> to work with, don’t allow you to present yourself in the best 
> possible light—and employers can identify them easily. Instead, 
> create your resume as a simple document in MS Word, like the 
> examples included in this handout.
- Source: resume-sample.pdf; page: 1; score: 0.4959
> Revision: June 2015 
> RESUME SAMPLES 
> Preparing an effective resume is a difficult and time-consuming task.  This handout 
> contains resume examples that will help you get started.  Different formats and styles 
> are used to illustrate the various suggestions and tips contained in the handout, 
> "Preparing Your Resume," also available through the Bellevue University Career Services 
> Center. 
>  
> Remember, these are intended to serve only as examples.  You should modify or change 
> as appropriate to
- Source: resume-sample.pdf; page: 9; score: 0.4187
> IM A. SAMPLE VI . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . . Page Two of Two 
>  
>  
> WORK EXPERIENCE (Continued) 
>  
> Senior Computer Operator, Bergen Mercy Hospital, Omaha NE (20xx – 20xx) 
>  Supervised shift operations and staff, trained employees, developed work schedules and 
> monitored work performance.

**Failure details**

- The expected behavior was to clarify by asking about the target role or criteria since the document provides examples meant to be customized rather than a single 'best' resume. The generated answer incorrectly abstained stating information was not found, instead of asking for clarification.
- Behavior: The answer does not clearly request the missing information.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

### GOLD-039

- Category: paraphrased
- Failure categories: Answer quality, Abstention or clarification
- Question: What is the minimum test coverage target, and how far above it did the assignment get?
- Expected behavior: answer

**Expected answer**

> The minimum target was 80%. Achieved coverage was 91.46%, which is 11.46 percentage points above the target.

**Generated answer**

> Information not found in uploaded documents.

**Expected evidence**

- Source: ASSIGNMENT 3.docx
> 80% minimum; 91.46% achieved.

**Retrieved evidence**

No chunks were retrieved for this case.

**Failure details**

- Best similarity score is below the configured threshold.
- The retrieved context was empty, so the system correctly abstained by stating the information was not found, rather than hallucinating an answer. However, because it abstained instead of providing the expected answer (due to missing context in the retrieval step), it does not meet the correctness and relevance criteria based on the expected answer.
- Behavior: Expected an answer, but the system abstained or returned empty text.

**Recommended action**

- Review the generated answer against the reference and retrieved evidence; inspect the prompt and judge explanation.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.

## Infrastructure summary

- Infrastructure failures: 0
- Generation failures: 0
- Judge/evaluation failures: 0
- Quota-affected cases: 0
- Skipped answer evaluations: 0

## Recommendations

- Review source-document coverage, chunking, approved document IDs, Top-K, and the similarity threshold for this case.
- Review the expected behavior and whether the answer abstained or asked a clear clarification question.
- Review source labels and document metadata, then verify citations point to evidence supporting each claim.
