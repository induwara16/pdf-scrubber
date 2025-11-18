<!-- Auto-generated guidance for AI coding agents working on this repo -->

# Copilot instructions for pdf-scrubber

This repository is a very small, single-script Python project whose purpose (from the repository name) is to scrub or redact PDF content. Below are the concrete, discoverable facts and focused guidance to help an AI coding agent be productive immediately.

- **Project layout**: single script at repository root: `pdf-scrubber.py`. There are no packages, no tests, and no CI configs in the repo.
- **Dependencies**: managed via `Pipfile`. The only declared runtime dependency is `pymupdf` (PyMuPDF). Target Python version is `3.12` as specified in `Pipfile`.

**Big picture / intent**

- The codebase currently contains one top-level script. Treat `pdf-scrubber.py` as the primary entrypoint for CLI work or library extraction. If you need to add features, prefer small, incremental edits to that file unless refactoring into a package is explicitly requested.

**Concrete developer workflows**

- Setup (using Pipenv):

  - Install dependencies: `pipenv install` (use Python 3.12 environment).
  - Run the script: `pipenv run python pdf-scrubber.py` or `python pdf-scrubber.py` from an environment where `pymupdf` is installed.

**Patterns and constraints discovered in this repo**

- Single-file CLI pattern: add flags and argument parsing directly in `pdf-scrubber.py` (or extract a small module next to it if complexity grows).
- Dependency changes: update `Pipfile` (add packages under `[packages]`) and prefer `pipenv lock` / `pipenv install` for reproducibility.

**Integration points**

- External library: `pymupdf` — any PDF I/O, parsing, redaction, or metadata work should rely on this library.

**What is not present (so do not assume)**

- No tests or test runner configuration present.
- No CI/CD or GitHub Actions workflows.
- No documentation or examples beyond filenames above.

**How the AI should make edits**

- Keep changes minimal and self-contained. Edits to `pdf-scrubber.py` are expected to be the common case.
- When adding new runtime packages, update the `Pipfile` accordingly.
- If refactoring to multiple modules, add a top-level package directory (for example `pdf_scrubber/`) and move logic there, but preserve the script `pdf-scrubber.py` as the thin CLI shim unless asked to remove it.

**Commit and review guidance**

- Use clear, scope-focused commit messages like: `feat: add redaction by page range` or `fix: handle encrypted PDFs using pymupdf`.

If anything above is unclear or you want richer examples (e.g., a small PyMuPDF code snippet, suggested CLI flags, or a minimal test harness), tell me which example to add and I will update this file.
