# Feature Specification: Job-Hunt Engine

**Feature Branch**: `001-job-hunt-engine`

**Created**: 2026-05-19

**Status**: Draft

**Input**: User description: "Generate the functional specification for the Job-Hunt Engine. Define the user behaviors, inputs, and system outcomes without mentioning specific coding languages. Structure the specification around these core workflows: [1. INPUT INGESTION MODALITIES] Automated Scan... Interception Inlet... [2. REGISTRY & DEDUPLICATION]... [3. DOCUMENT TAILORING & USER WORKFLOW]... [4. SYNC & DAILY NOTIFICATION]... [CONSTITUTION COMPLIANCE] Ensure this specification strictly satisfies the Data Privacy, Pragmatic Hybrid Computing, and Station Responsiveness mandates established in constitution.md v1.0.0."

## Clarifications

### Session 2026-05-19

- Q: Edge Case: Malformed/Dead Intercept URLs → A: Quarantine to `intercept_errors.log` and flag in daily email summary under "Failed Manual Extractions". Continue processing valid jobs.
- Q: Edge Case: Ingestion Rate Limits & Downtime → A: Implement a 3-tier exponential backoff retry for API calls. If failure persists, compile partial digest with "Ingestion Interrupted" warning and expose `--force-run` CLI flag for manual recovery.
- Q: Edge Case: Master Profile Corruption → A: Deploy upfront fail-fast schema validator. If corrupt, bypass loops and dispatch "System Blockage Alert" email with validation errors.
- Q: Edge Case: Missed Scheduled Runs → A: Enforce "Catch-Up" execution pattern using `last_run_date` in SQLite to trigger workflow immediately upon next login.
- Q: Clarification: AI Inference Reference Assets → A: System must strictly use `master_profile.json` (factual schema), `writing_style_guide.md` (tone anchor), and `summary_benchmarks.md` (few-shot templates) for local AI tailoring.
- Q: Clarification: Validation Gateway → A: Upfront boot verification must validate presence and schema of all three local reference files, halting and emailing a diagnostic alert if validation fails.
- Q: Clarification: Data Filtering & Extraction Schemas → A: Enforce Go/No-Go Gateway to skip mismatched criteria ('Skipped_Unmatched_Criteria') before tailoring. Extract structured JSON (Title, Company, Description, Salary, Location Type).
- Q: Clarification: Interactive Workflow & State Changes → A: Trigger desktop alert instantly upon `intercept.txt` read and clear it. Provide CLI CRM (`--update`) to transition job states ('Tailored', 'Applied', 'Archived').
- Q: Clarification: Performance & Resource Sandboxing → A: Cap local inference loops to 50% max hardware threads. Enforce 2-second throttling delays for outbound Google Drive API deliveries.
- Q: Clarification: External Dependency & Authentication Contracts → A: Validate Firecrawl token health before ingestion, logging 'Auth_Token_Expired' if failed. Use headless OAuth2 refresh-token for Google Drive uploads without browser prompts.
- Q: Clarification: Network & Local State Accordance → A: Execute 5-tier network ping loop on login, deferring to 'Pending_Network' if offline. SQLite must use a 5000ms busy timeout to handle concurrent CLI tracking.
- Q: Clarification: Architectural Boundaries & Tradeoffs → A: Strictly isolate PII/Master Profile from external networks (Firecrawl restricted to outbound URLs). Enforce single-tenant desktop scope, explicitly preventing cloud database migrations.

### Session 2026-05-26

- Q: Search Criteria Configuration → A: Initialize `config/search_criteria.json` to handle query variables. The Go/No-Go Gateway inside `src/core/database.py` must run pre-filtering loops matching target job titles, a minimum salary floor, and allowed location type tags parsed from this config.
- Q: Desktop Notifications → A: Avoid external libraries. Implement the Windows toast notifications inside `src/core/orchestrator.py` using a native, clean background PowerShell subprocess wrapper.
- Q: Testing State & Dry-Run → A: Implement a dedicated `--dry-run` CLI execution mode flag. If cloud API keys or Google credentials are missing, route storage sync loops to a local `data/mock_drive/Job_Applications/YYYY-MM-DD` path and dump the compiled daily HTML digest string straight into `data/digest_email_debug.html`.
- Q: AI Node Configuration → A: Confirm the local processing model configuration parameter as `llama3`.
- Q: Google Drive Folder Structure → A: Job Applications folder should live inside a root folder called "Job Applications" and every daily folder should only have the date (e.g., `YYYY-MM-DD`).
- Q: Email Markup & Dark Mode → A: Daily digest HTML email uses explicitly defined theme-resilient CSS and inline styling to ensure complete legibility independent of reader dark/light mode settings.



## User Scenarios & Testing *(mandatory)*

### User Story 1 - Automated Daily Job Discovery (Priority: P1)

The user relies on the system to automatically wake up once per day to search for new job postings that match their specific salary, location, and title criteria. This eliminates the need for manual daily search routines.

**Why this priority**: Core value proposition. Automates the top-of-funnel discovery phase entirely.

**Independent Test**: The system can be triggered manually or via scheduler to scan for jobs based on a configuration file, returning a list of new opportunities without requiring any document tailoring.

**Acceptance Scenarios**:

1. **Given** the daily scheduled trigger time occurs, **When** the automated scan runs, **Then** it discovers new job postings matching the search criteria.
2. **Given** the system discovers matching jobs, **When** it completes the scan, **Then** the job details are extracted and passed to the registry.

---

### User Story 2 - Manual Job Interception (Priority: P2)

The user finds an interesting job posting while browsing casually and pastes the URL into a local `intercept.txt` file. The system prioritizes this manual entry, processes the job immediately or during the next cycle, and automatically clears the file so it's ready for the next interception.

**Why this priority**: Provides a necessary fallback and manual override for discovering jobs outside the automated scan's reach.

**Independent Test**: The system can be provided a text file with URLs, read the file, extract data for those specific URLs, and empty the file upon completion.

**Acceptance Scenarios**:

1. **Given** there are URLs in the `intercept.txt` file, **When** the system runs, **Then** it prioritizes processing these URLs before automated discovery.
2. **Given** the system successfully reads and processes the URLs, **When** the cycle finishes, **Then** the `intercept.txt` file is cleared automatically.

---

### User Story 3 - Registry Deduplication (Priority: P1)

The user does not want to see or process the same job twice, even if the employer posts it on multiple different job boards. The system intercepts the job, calculates its unique signature based on company and title, and discards it if it has been seen before.

**Why this priority**: Prevents wasted processing cycles, hallucinated duplicate documents, and unnecessary user notifications.

**Independent Test**: Can be tested by feeding the system two identical roles from different URLs and verifying only one is processed and logged.

**Acceptance Scenarios**:

1. **Given** a newly discovered job posting, **When** the company and job title combination already exists in the registry, **Then** the system logs the primary occurrence and discards the new duplicate without processing it.

---

### User Story 4 - Local Document Tailoring (Priority: P1)

The user wants a customized resume and cover letter for a discovered job without sending their PII to the cloud or locking up their computer. The system compares the job description against a local master profile and generates tailored documents emphasizing genuine matching experience via local background inference.

**Why this priority**: Core value proposition for conversion (applications). Saves the user hours of manual tailoring.

**Independent Test**: Can be tested by providing a sample job description and master profile and verifying that tailored documents are output without using network activity for the inference generation.

**Acceptance Scenarios**:

1. **Given** a valid job posting and local master profile, **When** the tailoring process begins, **Then** it generates a resume and cover letter matching the user's background to the job requirements.
2. **Given** the local inference is running, **When** the OS load is monitored, **Then** the inference process executes with low priority, ensuring the user's workstation remains fluid.

---

### User Story 5 - Sync & Daily Notification Digest (Priority: P2)

The user wants a clean, actionable summary of the day's opportunities. At the end of the run, the system syncs all tailored documents to a structured Google Drive directory and emails the user a concise digest with direct links to the generated assets and match justifications.

**Why this priority**: Closes the loop. Turns automated processing into actionable manual submissions.

**Independent Test**: Can be tested by triggering the notification module with mock generated documents and verifying the email structure and Drive links are correct.

**Acceptance Scenarios**:

1. **Given** tailored documents have been generated, **When** the run completes, **Then** the documents are uploaded to a dated Google Drive directory.
2. **Given** the upload is successful, **When** the final step executes, **Then** an email digest is sent to the user containing a summary table, match justifications, and direct Drive links.

### Edge Cases

- **Malformed/Dead Intercept URLs**: System does not halt. Fails extraction gracefully, quarantines the URL to `intercept_errors.log`, flags it in the daily email summary under a "Failed Manual Extractions" table, and continues processing valid jobs.
- **Ingestion Rate Limits & Downtime**: Implements a 3-tier exponential backoff retry mechanism. If downtime persists, compiles a partial digest, prepends an "Ingestion Interrupted" warning banner to the morning email with timestamps, and exposes a `--force-run` CLI flag for recovery.
- **Master Profile Corruption**: Deploys an upfront fail-fast schema validator. If structural keys are missing/corrupt, it bypasses all API/AI loops immediately and dispatches an emergency "System Blockage Alert" email with schema validation errors.
- **Missed Scheduled Runs**: Enforces a "Catch-Up" execution pattern using a `last_run_date` state tracker in SQLite. If powered off during a scheduled window, triggers immediately upon next OS-level login.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST execute an automated scan once daily upon system boot to discover jobs based on criteria (salary, location, title).
- **FR-002**: System MUST read, prioritize, and clear job URLs from a local `intercept.txt` file.
- **FR-003**: System MUST delegate data ingestion to the cloud API.
- **FR-004**: System MUST enforce unique deduplication based on `SHA256(Lower(Company) + Lower(Job Title))`.
- **FR-005**: System MUST discard duplicate job postings before any document tailoring occurs.
- **FR-006**: System MUST generate tailored resumes and cover letters using local inference against a local master profile.
- **FR-007**: System MUST NOT fabricate or hallucinate user experience during document generation.
- **FR-008**: System MUST execute the local inference processes at a low OS-level process priority.
- **FR-009**: System MUST upload the tailored documents to a structured, dated Google Drive folder.
- **FR-010**: System MUST dispatch a single daily digest email with a summary table, match justifications, and Google Drive links.
- **FR-011**: System MUST process all sensitive data locally, ensuring no PII is sent to third-party cloud LLMs.
- **FR-012**: System MUST quarantine failed `intercept.txt` URLs to `intercept_errors.log` and report them in the daily digest without halting execution.
- **FR-013**: System MUST implement a 3-tier exponential backoff retry for cloud API calls and support a `--force-run` CLI flag for recovery.
- **FR-014**: System MUST perform upfront boot verification and schema validation on the three reference assets (`master_profile.json`, `writing_style_guide.md`, `summary_benchmarks.md`) and dispatch an emergency diagnostic email if corrupted/missing, halting downstream loops.
- **FR-015**: System MUST track the `last_run_date` in SQLite and execute a catch-up run immediately upon user login if a scheduled run was missed.
- **FR-016**: System MUST exclusively use `master_profile.json` for all factual career data to prevent fabrication.
- **FR-017**: System MUST inject `writing_style_guide.md` into the AI context to enforce tone, voice, and markdown formatting.
- **FR-018**: System MUST utilize `summary_benchmarks.md` as structural templates for generating professional summaries.
- **FR-019**: System MUST execute a Go/No-Go compatibility scan and flag incompatible jobs as 'Skipped_Unmatched_Criteria' without tailoring.
- **FR-020**: System MUST extract structured JSON from job boards including Title, Company, Description, Salary, and Location Type.
- **FR-021**: System MUST trigger an OS-level desktop alert and immediately clear `intercept.txt` upon successful system read.
- **FR-022**: System MUST provide a `--update` CLI flag to list 'Tailored' jobs and allow state transitions to 'Applied' or 'Archived'.
- **FR-023**: System MUST cap background local inference thread utilization at a maximum ceiling of 50% of available hardware capacity.
- **FR-024**: System MUST execute sequential loops with 2-second throttling delays for all outbound Google Drive API deliveries to batch the daily digest.
- **FR-025**: System MUST validate Firecrawl API token health before execution and halt with an 'Auth_Token_Expired' status if unauthorized.
- **FR-026**: System MUST utilize a headless OAuth2 refresh-token architecture for Google Drive API uploads to prevent interactive browser prompts.
- **FR-027**: System MUST perform a 5-tier network ping loop at 10-second intervals upon OS login, deferring execution to 'Pending_Network' if offline.
- **FR-028**: System MUST configure the SQLite connection with a mandatory 5000ms busy timeout parameter to resolve read/write concurrency.
- **FR-029**: System MUST absolutely isolate all master profile data and generated PII from external networks, restricting cloud usage to public URL ingestion.
- **FR-030**: System MUST enforce a single-tenant, file-based desktop architecture, preventing multi-tenant cloud database migrations.


### Key Entities

- **Job Posting**: Represents a discovered opportunity containing Title, Company, Description, Location, Salary, and Source URL.
- **Master Profile**: A local data store (`master_profile.json`) containing the user's authentic work history, skills, and personal information.
- **Writing Style Guide**: A local anchor (`writing_style_guide.md`) enforcing tone, personalized voice, and markdown constraints.
- **Summary Benchmarks**: A local reference (`summary_benchmarks.md`) containing gold-standard templates for summary generation.
- **Application Asset**: A generated document (resume or cover letter) tailored to a specific Job Posting.
- **Daily Digest**: The summary report sent to the user aggregating all Job Postings and Application Assets for a given run.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% of PII data processing remains local, with 0 bytes of sensitive data transmitted to cloud LLMs.
- **SC-002**: System successfully deduplicates 100% of cross-platform job postings with matching company and title names.
- **SC-003**: The user's workstation maintains UI fluidity (no noticeable stutter or lockup) while background local inference generates documents.
- **SC-004**: End-to-end processing (from ingestion to email notification) completes without manual intervention.
- **SC-005**: Document tailoring successfully aligns user's actual background to job descriptions without inserting non-existent experience.

## Assumptions

- User has a consistent internet connection to reach external ingestion APIs, Google Drive, and their email provider.
- User's workstation is powerful enough to run local inference models, even at low process priority.
- The user will handle the actual submission of the applications manually.
- The cloud ingestion API usage will remain within the free tier or a user-approved low-cost tier.
