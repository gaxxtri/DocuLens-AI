# Development Status

## Completed and verified

- Modular PDF extraction, manipulation, conversion, generation, document intelligence, and RAG workflows.
- Streamlit UI with ten navigation sections, shared Purple Frost theme, and session-based dashboard metrics.
- Printed OCR and scanned-page detection using Windows Tesseract; local TrOCR CPU inference was exercised.
- Local Sentence Transformers embeddings, FAISS search/source metadata, and live Ollama `llama3.2` answer/citation/refusal test.
- Synthetic test coverage for page/document output structure, invalid inputs, downloads, and Streamlit AppTest workflows.
- Latest complete test run on 2026-12-08: **74 passed, 3 skipped, 0 failed**. The three opt-in model tests were separately enabled and passed (one Ollama test; two TrOCR tests).
- Python compilation passed. The installed Tesseract executable and local Ollama service/model were available.

## Remaining limitations and release blockers

- The workspace does not contain a `.git` directory or configured Git remote. No commit or push can be performed until the intended repository and branch are provided/configured.
- The final UI screenshots are absent. A manual screenshot capture checklist is in [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md).
- No license file is present; licensing must be decided before redistribution.
- DOCX conversion cannot guarantee exact layout for arbitrary PDF structures.
- Invoice/receipt extraction is heuristic and requires review. No representative real documents were available for accuracy validation.
- Handwriting tests use a generated script-font fixture, not human-written samples. Segmentation is heuristic and confidence is not calibrated.
- RAG collection and chat history are session-local; no durable UI persistence or multi-user isolation exists.

## External setup

- Windows OCR: `winget install --id UB-Mannheim.TesseractOCR --exact`
- Ollama: `winget install --id Ollama.Ollama --exact`
- Default chat model: `ollama pull llama3.2`
- Sentence Transformers and TrOCR model weights download/cache locally on first use; `sentencepiece` is declared in `requirements.txt`.
- Poppler is not required for the implemented PyMuPDF rendering workflow.

See [TEST_REPORT.md](TEST_REPORT.md), [FEATURE_STATUS.md](FEATURE_STATUS.md), [TEST_RESULTS.csv](TEST_RESULTS.csv), and [docs/TESTING.md](docs/TESTING.md) for results and reproduction steps.
