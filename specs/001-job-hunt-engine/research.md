# Phase 0: Outline & Research

## Tech Stack Decisions
- **Decision:** Python 3.11+
- **Rationale:** Excellent support for local AI orchestration (`ollama-python`), SQLite integration, and external Google APIs.
- **Alternatives considered:** Node.js (TypeScript) - rejected due to stronger python AI ecosystem.

- **Decision:** SQLite
- **Rationale:** Native support in Python, no background service required, file-based, fits single-tenant scope.
- **Alternatives considered:** PostgreSQL - rejected as it violates the local-first, low-overhead constitution.

- **Decision:** Firecrawl API
- **Rationale:** Capable of rendering JS-heavy job boards and returning structured JSON, avoiding fragile DOM scraping.
- **Alternatives considered:** Beautiful Soup - rejected due to modern job boards using SPA/React rendering.
