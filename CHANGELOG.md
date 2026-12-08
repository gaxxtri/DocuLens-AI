# Changelog

## Unreleased — project release documentation

- Audited the source tree, feature implementations, dependencies, configuration, local model prerequisites, test fixtures, and repository readiness.
- Updated the project README and added architecture, user, testing, and screenshot-capture documentation.
- Corrected direct requirements for runtime imports and removed dependencies not used by project code.
- Extended Git ignore rules for local configuration, model caches, logs, temporary files, and test artifacts.

## Purple Frost interface and verification

- Applied the five-color Purple Frost palette with centralized theme configuration and shared page components.
- Redesigned the dashboard, navigation, feature page layouts, and RAG chat presentation while preserving the ten sections.
- Added dashboard quick text extraction, session activity/status metrics, and AppTest coverage for navigation and focused workflows.
- Deferred handwriting model imports so ordinary Streamlit startup/AppTest does not eagerly load the large OCR model.

## PDF capabilities and quality improvements

- Added modular PDF extraction, manipulation, conversion, generation, OCR, document intelligence, and multi-PDF RAG workflows.
- Added OCR fallback for scanned pages during RAG ingestion, page/document-aware chunk metadata, FAISS retrieval, local Ollama inference, citations, and low-relevance refusal.
- Expanded synthetic regression coverage for output structure, invalid inputs, output downloads, OCR/document parsing, and RAG behavior.
- Documented limitations in heuristic invoice/receipt extraction, generated-font handwriting checks, and PDF-to-DOCX layout fidelity.

This changelog summarizes delivered project milestones from the current source and documentation. No prior Git history is available in this workspace to establish historical release dates or commit attribution.
