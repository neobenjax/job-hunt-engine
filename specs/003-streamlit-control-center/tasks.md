# Tasks: Streamlit Control Center

**Input**: Design documents from `specs/003-streamlit-control-center/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md

**Tests**: N/A (Manual acceptance verification defined in spec.md)

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- Paths assume single project structure as specified in plan.md

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Verify and setup Streamlit Python environment in requirements.txt
- [ ] T002 Create application directories at src/ui/
- [ ] T003 [P] Initialize base Streamlit entry point at src/ui/control_center.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T004 Implement native data folder and file initialization logic in src/ui/control_center.py
- [ ] T005 [P] Create non-blocking subprocess pipeline runner in src/ui/control_center.py
- [ ] T006 Configure main page metadata and layout structure in src/ui/control_center.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Manage Intercept Jobs (Priority: P1) 🎯 MVP

**Goal**: Manage job URLs and execute the core orchestrator daemon from a graphical UI, displaying outputs.

**Independent Test**: Save valid job URLs to `data/intercept.txt`, verify formatting, click "Run Orchestrator", and check the running output in the UI log console.

### Implementation for User Story 1

- [ ] T007 [US1] Implement job URL text input and protocol validation in src/ui/control_center.py
- [ ] T008 [US1] Implement URL formatting and append logic to data/intercept.txt in src/ui/control_center.py
- [ ] T009 [US1] Implement orchestrator execution trigger button in src/ui/control_center.py
- [ ] T010 [US1] Integrate orchestrator subprocess execution tracking and loading states in src/ui/control_center.py
- [ ] T011 [US1] Implement real-time stdout logs streaming UI container in src/ui/control_center.py

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Sandbox Testing Playground (Priority: P2)

**Goal**: Bi-directional text area synced with sandbox files, dropdown to select output document type, run sandbox harness, toggle views (raw vs rendered), and reset workflow.

**Independent Test**: Modify the scratch job text in sandbox UI, choose an output type, click "Run Sandbox Harness", toggle views to see rendered markdown output, and click "Reset Workflow" to verify files/UI states are wiped.

### Implementation for User Story 2

- [ ] T012 [P] [US2] Implement bi-directional text area synced with data/sandbox/scratch_job.txt in src/ui/control_center.py
- [ ] T013 [US2] Implement document type dropdown and harness run trigger button in src/ui/control_center.py
- [ ] T014 [US2] Implement sandbox output viewer with raw and rendered toggle views for data/sandbox/sandbox_output.md in src/ui/control_center.py
- [ ] T015 [US2] Implement reset button to clear session state and wipe files in src/ui/control_center.py

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T016 [P] Add polish, modern design styling, and error handling banners in src/ui/control_center.py
- [ ] T017 [P] Update feature documentation and quickstart instructions in specs/003-streamlit-control-center/quickstart.md
- [ ] T018 Execute validation of all scenarios in specs/003-streamlit-control-center/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - May integrate with US1 but should be independently testable

### Within Each User Story

- Models/Core functions before UI integrations
- Core implementation before integration
- Story complete before moving to next priority

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, all user stories can start in parallel (if team capacity allows)
- Models/Core logic within a story marked [P] can run in parallel
- Different user stories can be worked on in parallel by different team members

---

## Parallel Example: User Story 2

```bash
# Launch bi-directional text sync task:
Task: "Implement bi-directional text area synced with data/sandbox/scratch_job.txt in src/ui/control_center.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Each story adds value without breaking previous stories
