<!--
Sync Impact Report
- Version: [New Template] -> 1.0.0
- Modified Principles:
  - Added: Principle 1 (Data Privacy & Isolation)
  - Added: Principle 2 (Pragmatic Hybrid Computing)
  - Added: Principle 3 (Cost-Controlled Operation)
  - Added: Principle 4 (Multi-Platform Deduplication)
  - Added: Principle 5 (Station Responsiveness)
- Added Sections: N/A
- Removed Sections: [SECTION_2_NAME], [SECTION_3_NAME] (Template placeholders replaced by precise principles)
- Templates requiring updates: 
  - .specify/templates/plan-template.md (⚠ pending)
  - .specify/templates/spec-template.md (⚠ pending)
  - .specify/templates/tasks-template.md (⚠ pending)
- Follow-up TODOs: Align tasks.md and templates.
-->
# Job Hunt Engine Constitution

## Core Principles

### I. Data Privacy & Isolation
All sensitive data, master profiles, and application histories must reside exclusively on-device. Personally Identifiable Information (PII) must never be sent to third-party cloud LLMs.

### II. Pragmatic Hybrid Computing
Storage and inference are local-first (SQLite and local Ollama nodes). However, data ingestion is explicitly delegated to the hosted Firecrawl Cloud API to leverage its Fire-engine proxy networks and anti-bot evasion systems, eliminating local browser infrastructure maintenance.

### III. Cost-Controlled Operation
Processing runs at zero cost using local compute. Ingestion must operate strictly within the bounds of the Firecrawl API free tier (or low-cost tier if scaled manually), preventing unexpected recurring cloud bills.

### IV. Multi-Platform Deduplication
The registry minimizes processing bloat by enforcing an immutable unique natural index on `SHA256(Lower(Company) + Lower(Job Title))` to prevent duplicate application pipelines. URL is excluded from the hash calculation to ensure perfect multi-platform deduplication.

### V. Station Responsiveness
Ollama inference loops must run under low OS-level process priorities (using nice values or process thread priority classes) to ensure the host workstation remains highly responsive for daily development workflows.

## Governance

All Pull Requests and architectural reviews must verify compliance with these core principles. Any violation requires explicit justification and must be reviewed against the Cost-Controlled Operation and Data Privacy & Isolation constraints.

**Version**: 1.0.0 | **Ratified**: 2026-05-19 | **Last Amended**: 2026-05-19
