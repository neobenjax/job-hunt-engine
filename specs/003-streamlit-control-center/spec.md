# Feature Specification: Control Center Interface

**Feature Branch**: `003-streamlit-control-center`

**Created**: 2026-05-28

**Status**: Resolved

**Input**: User description: "Create a new feature specification for the "Streamlit Control Center" (Feature 003). This feature must deliver a lean, Python-native graphical interface to manage local automation files without introducing heavy JavaScript front-end dependencies..."

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Manage Intercept Jobs (Priority: P1)

As a user, I want to manage job URLs and trigger the core daemon from a graphical interface, so that I don't have to manually edit text files and run terminal commands.

**Why this priority**: Managing job URLs is the core functionality of the automation engine, and providing a GUI simplifies the daily workflow significantly.

**Independent Test**: Can be fully tested by entering valid URLs, observing them written to the file, and clicking the execute button while observing the orchestrator output in the UI.

**Acceptance Scenarios**:

1. **Given** the UI is loaded, **When** I enter valid HTTP/HTTPS URLs and save, **Then** the URLs are wrapped in single quotes and appended to the intercept queue file.
2. **Given** the UI is loaded, **When** I enter invalid URLs and save, **Then** the system shows a validation error and does not save them.
3. **Given** valid URLs are saved, **When** I click the execute button, **Then** the UI shows a loading state, disables duplicate submissions, triggers the core daemon, and displays the execution output logs.

---

### User Story 2 - Sandbox Testing Playground (Priority: P2)

As a developer/tester, I want a bi-directional text interface synced with the sandbox files, so that I can rapidly iterate and test document generation without context switching.

**Why this priority**: Testing LLM prompts and document generation requires frequent iterations, which a dedicated GUI heavily optimizes.

**Independent Test**: Can be fully tested by modifying the scratch job text, selecting an output type, triggering the harness, and viewing the rendered markdown output.

**Acceptance Scenarios**:

1. **Given** the sandbox UI, **When** I edit the text area, **Then** my changes are synchronized with the sandbox workspace text file.
2. **Given** the sandbox UI, **When** I select a document type and click the execute button, **Then** the sandbox execution harness is triggered and the resulting output document is displayed in a toggleable view (Raw vs. Rendered).
3. **Given** I am in the sandbox UI, **When** I click "Reset Workflow", **Then** the UI state clears and the contents of the scratch and output files are wiped.

### Edge Cases

- **Missing Files**: On UI boot, if any required directory or data file (e.g., the intercept queue or sandbox workspace) is missing, the backend must programmatically initialize the directories and create empty file placeholders natively instead of throwing an unhandled file exception.
- **Long Execution Outputs**: To prevent UI thread lockups, background execution of scripts must utilize non-blocking pipelines. The terminal stdout lines must be streamed and flushed into a scrolling graphical box in real-time.
- **Process Crashes & Hangs**: The UI wrapper must actively track the subprocess exit code. If the background daemon crashes (exit code is not 0), the loading spinner must dismiss, the action buttons must re-enable, and a prominent error banner must display the stderr log context for easy debugging.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST provide a lean graphical interface without heavy frontend web dependencies.
- **FR-002**: System MUST provide a text input area for job URLs in the Intercept Manager.
- **FR-003**: System MUST validate input URLs for HTTP/HTTPS protocol before saving.
- **FR-004**: System MUST format URLs in single quotes and append them to the intercept queue file.
- **FR-005**: System MUST provide a button to execute the core automation daemon.
- **FR-006**: System MUST show a loading state and block duplicate submissions during execution.
- **FR-007**: System MUST capture and display terminal output from the orchestrator process.
- **FR-008**: System MUST provide a bi-directional text area synced with the sandbox workspace text file.
- **FR-009**: System MUST provide a dropdown to select document output type in the Sandbox Playground.
- **FR-010**: System MUST provide a button to execute the sandbox harness.
- **FR-011**: System MUST fetch and display the generated output document post-execution, with a toggle between Raw Text and Visually Rendered views.
- **FR-012**: System MUST provide a "Reset Workflow" button to wipe UI state, scratch job, and output files.
- **FR-013**: System MUST update project documentation to reflect the new graphical interface.

### Key Entities

- **Job URL**: A validated HTTP/HTTPS link to a job posting.
- **Sandbox Job Text**: The raw text content of a job posting used for testing prompts.
- **Sandbox Output Document**: The generated output from the sandbox harness.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can successfully save job URLs and trigger the orchestrator directly from the UI without touching the terminal.
- **SC-002**: The Sandbox UI accurately reflects the content of the underlying text files in real-time.
- **SC-003**: The UI prevents duplicate process executions when a job is already running.
- **SC-004**: Project documentation clearly explains how to use the new Control Center alongside existing CLI methods.

## Assumptions

- The framework chosen for the graphical interface meets the "lean, no heavy frontend dependencies" requirement (e.g., Streamlit, as suggested by the feature title).
- The system executing the UI has the necessary runtime environment installed.
- The paths to the data files and scripts are correctly configured in the underlying application.
