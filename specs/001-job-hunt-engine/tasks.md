---
description: "Task list for Job-Hunt Engine feature implementation"
---

# Tasks: Job-Hunt Engine

**Input**: Design documents from `/specs/001-job-hunt-engine/`

**Prerequisites**: plan.md, spec.md, data-model.md, quickstart.md, contracts/

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Initialize Python project with required dependencies in `requirements.txt`
- [x] T002 [P] Create directory structure per plan: `src/core`, `src/ingestion`, `src/tailoring`, `src/sync`, `src/cli`, `tests/`
- [x] T003 [P] Configure pytest in `pytest.ini`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [x] T004 Setup SQLite database initialization and migrations in `src/core/database.py` with 5000ms busy timeout
- [x] T005 [P] Create master orchestrator loop with 5-tier network ping in `src/core/orchestrator.py`
- [x] T006 [P] Implement config validator for reference assets in `src/core/config.py`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Automated Daily Job Discovery (Priority: P1) 🎯 MVP

**Goal**: Automatically wake up once per day to search for new job postings matching criteria via Firecrawl

**Independent Test**: Execute orchestrator to return a list of JSON job structures without requiring tailoring loops.

### Implementation for User Story 1

- [x] T007 [P] [US1] Create jobs entity model in `src/core/database.py`
- [x] T008 [US1] Implement Firecrawl API wrapper in `src/ingestion/firecrawl_client.py` using `ingestion_schema.json`
- [x] T009 [US1] Add exponential backoff retry logic in `src/ingestion/firecrawl_client.py`
- [x] T010 [US1] Integrate extraction flow into `src/core/orchestrator.py`

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 3 - Registry Deduplication (Priority: P1)

**Goal**: Prevent duplicate job entries using SHA256 composite keys and strict matching criteria

**Independent Test**: Insert identical jobs and verify only one processes; insert unmatched jobs and verify 'Skipped_Unmatched_Criteria'.

### Implementation for User Story 3

- [x] T011 [P] [US3] Implement deduplication SHA256 hash generator in `src/core/database.py`
- [x] T012 [US3] Add Go/No-Go Gateway to skip unmatched criteria in `src/core/database.py`

**Checkpoint**: Job registry should actively reject duplicates and mismatches.

---

## Phase 5: User Story 4 - Local Document Tailoring (Priority: P1)

**Goal**: Generate personalized resumes and cover letters using local Ollama without PII leaks

**Independent Test**: Feed mock job JSON and master profile, verify tailored output without network usage.

### Implementation for User Story 4

- [x] T013 [P] [US4] Implement Ollama integration in `src/tailoring/ollama_client.py`
- [x] T014 [US4] Enforce 50% max hardware thread capping in `src/tailoring/ollama_client.py`
- [x] T015 [US4] Inject `writing_style_guide.md` and `summary_benchmarks.md` into prompts within `src/tailoring/ollama_client.py`

**Checkpoint**: Tailoring runs entirely offline and correctly respects style guidelines.

---

## Phase 6: User Story 2 - Manual Job Interception (Priority: P2)

**Goal**: Prioritize manually pasted URLs from `intercept.txt`

**Independent Test**: Read `intercept.txt`, trigger desktop alert, extract URLs, and clear file

### Implementation for User Story 2

- [x] T016 [P] [US2] Implement `intercept.txt` reader and file clearing logic in `src/core/orchestrator.py`
- [x] T017 [US2] Add desktop alert notification trigger in `src/core/orchestrator.py` for intercept claim

---

## Phase 7: User Story 5 - Sync & Daily Notification Digest (Priority: P2)

**Goal**: Upload documents to Google Drive and email digest safely

**Independent Test**: Trigger sync with mock docs and verify Drive upload via Headless OAuth2

### Implementation for User Story 5

- [x] T018 [P] [US5] Implement Headless OAuth2 Drive client in `src/sync/drive_client.py`
- [x] T019 [US5] Implement 2-second throttling delays in `src/sync/drive_client.py`
- [x] T020 [US5] Implement digest email compilation in `src/sync/drive_client.py`

---

## Phase 8: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T021 [P] Implement CLI CRM interactive `--update` flag in `src/cli/crm.py`
- [x] T022 [P] Verify quickstart guide flows cleanly end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel (within Phase 2)
- Once Foundational phase completes, US1, US3, US4, US2, and US5 can technically start in parallel (if team capacity allows, noting that deduplication affects discovery flow downstream)
- Different user stories can be worked on in parallel by different modules (e.g. `sync` vs `tailoring`)

## Implementation Strategy

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add US1 (Discovery) → MVP
3. Add US3 (Deduplication) → Ensures MVP database stays clean
4. Add US4 (Tailoring) → Brings core LLM value offline
5. Add US2 & US5 → Manual overrides and reporting loop closure
6. Final Polish → CLI integration
