# Research & Technical Decisions

## Decision 1: UI Framework
**Decision**: Streamlit
**Rationale**: The user explicitly specified Streamlit as the primary UI framework to deliver a lean, Python-native graphical interface without introducing heavy JavaScript front-end dependencies.
**Alternatives considered**: Tkinter, PyQt, Gradio. Streamlit was chosen for its rapid development capabilities and native web-like feel without writing HTML/JS.

## Decision 2: Background Execution & Streaming
**Decision**: `subprocess.Popen` with non-blocking stdout reading.
**Rationale**: To prevent UI thread lockups and allow real-time streaming of terminal outputs, `subprocess.Popen` will be used. Streamlit's `st.write_stream` or periodic UI refreshes will flush the stdout lines into a scrolling graphical box in real-time.
**Alternatives considered**: `subprocess.run` (blocking, causes lockups). Celery/Redis (too heavy, violates "run locally out-of-the-box" constraint).

## Decision 3: Subprocess Error Handling
**Decision**: Active exit code tracking via Popen.poll().
**Rationale**: As specified by the edge cases, if the daemon crashes (exit code != 0), the UI must display a prominent error banner with the stderr context and re-enable action buttons.
**Alternatives considered**: Parsing output logs for "Error" strings (fragile).
