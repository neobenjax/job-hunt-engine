# Tasks: Ollama Prompt Sandbox Harness

**Input**: Design documents from `/specs/002-ollama-prompt-sandbox/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/cli-schema.md

**Tests**: Unit and integration tests are requested to ensure robust extraction of prompt assembly logic and harness CLI correctness.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root
- Paths shown below assume single project structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Initialize the sandbox scratch directories: create `data/sandbox/` and add standard placeholder `data/sandbox/scratch_job.txt`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [ ] T002 Refactor `src/tailoring/ollama_client.py` to extract prompt compilation and configuration (e.g., creating `prepare_tailoring_payload`) from inference execution
- [ ] T003 [P] Add unit tests in `tests/unit/test_ollama_client_refactor.py` to verify the refactored prompt compiler matches original prompt outputs
- [ ] T004 Ensure `psutil` and `ollama` python libraries are verified inside the environment's `requirements.txt` file

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel/sequence

---

## Phase 3: User Story 1 - Rapid Prompt Iteration via Local Scratch Input (Priority: P1) 🎯 MVP

**Goal**: Load job description from local scratch file, load reference assets, run local Ollama inference, and write tailored output.

**Independent Test**: Execute CLI command, verify correct prompt generation and markdown file output creation.

### Tests for User Story 1

- [ ] T005 [P] [US1] Create integration test in `tests/integration/test_sandbox_harness_us1.py` with mocked Ollama calls to verify correct loading, error toast dispatching, and output file writing

### Implementation for User Story 1

- [ ] T006 [P] [US1] Create CLI entrypoint file `src/cli/sandbox_harness.py` with standard `argparse` arguments (`--type`, `--model`, `--input`, `--output`)
- [ ] T007 [US1] Implement input loading in `src/cli/sandbox_harness.py`: Read job description from `--input` (default `data/sandbox/scratch_job.txt`) and load master profile/reference files
- [ ] T008 [US1] Add error validation in `src/cli/sandbox_harness.py`: Trigger native Windows toast notifications via PowerShell `show_toast` (imported from `src/core/orchestrator.py`) if input file is missing or reference assets are corrupt/missing
- [ ] T009 [US1] Implement local Ollama API execution in `src/cli/sandbox_harness.py`: Assemble system/user messages using extracted functions from `src/tailoring/ollama_client.py` and run basic synchronous chat generation

**Checkpoint**: At this point, User Story 1 should be fully functional and testable independently

---

## Phase 4: User Story 2 - Real-Time Streaming Output (Priority: P2)

**Goal**: Stream LLM output live to stdout and write chunks to the output markdown file concurrently.

**Independent Test**: Run script, see tokens stream on terminal, and check output markdown file size grow.

### Tests for User Story 2

- [ ] T010 [P] [US2] Create unit test in `tests/unit/test_sandbox_streaming.py` to verify the chunk generator correctly writes to file and stdout

### Implementation for User Story 2

- [ ] T011 [US2] Update Ollama API call in `src/cli/sandbox_harness.py` to use `stream=True` and capture output chunk generator
- [ ] T012 [US2] Implement stdout print + file write stream loop in `src/cli/sandbox_harness.py` to write chunks to console and concurrently write/flush them to `--output` (default `data/sandbox/sandbox_output.md`)

**Checkpoint**: At this point, User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Constrained Inference Execution (Priority: P3)

**Goal**: Limit CPU cores/threads and lower process priority.

**Independent Test**: Run script, confirm threads cap is applied to options, and process priority is set to BELOW_NORMAL.

### Tests for User Story 3

- [ ] T013 [P] [US3] Create unit test in `tests/unit/test_sandbox_resources.py` to mock and verify CPU thread limit calculations and process priority switching

### Implementation for User Story 3

- [ ] T014 [US3] Implement resource constraints in `src/cli/sandbox_harness.py`: Set thread count limit using `max(1, total_cores // 2)` and configure `num_thread` in Ollama options
- [ ] T015 [US3] Implement OS priority lowering in `src/cli/sandbox_harness.py`: Lower python process priority to `BELOW_NORMAL_PRIORITY_CLASS` on Windows (or nice `10` on POSIX) using `psutil` during execution

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [ ] T016 Run linting and black formatting on all modified python files: `src/tailoring/ollama_client.py`, `src/cli/sandbox_harness.py`, and test files
- [ ] T017 Run all unit and integration tests using `pytest` to verify no regressions and 100% test passing rate
- [ ] T018 Execute manual verification steps as detailed in `specs/002-ollama-prompt-sandbox/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 → P2 → P3)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after User Story 1 (Phase 3) - Streams output from the core Ollama logic implemented in US1
- **User Story 3 (P3)**: Can start after User Story 2 (Phase 4) - Applies resource caps to the streaming inference execution from US2

---

## Parallel Example: User Story 1

```bash
# Launch test task and entrypoint creation task together:
Task: "Create integration test in tests/integration/test_sandbox_harness_us1.py"
Task: "Create CLI entrypoint file src/cli/sandbox_harness.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Verify output in `data/sandbox/sandbox_output.md`

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently (MVP!)
3. Add User Story 2 → Test streaming live to console + output file
4. Add User Story 3 → Verify CPU thread usage and process priority
5. Each story adds value without breaking previous stories

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
