# Testing

## Environment

The current release validation was run on Windows with Python 3.12.10, the project's `.venv`, Streamlit 1.68.0, pytest 9.2.0, cached Sentence Transformers and TrOCR model files, a running local Ollama service with `llama3.2`, and Windows Tesseract 5.4.0. The project's `requirements.txt` is the dependency source of truth.

The test fixtures are synthetic PDFs and images. Passing tests demonstrate that code paths, expected structures, generated outputs, and selected local integrations work for those fixtures. They do not measure real-world OCR, document extraction, or handwriting accuracy.

## Standard checks

Run these commands from the project root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py config.py ui modules utils tests
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests\test_streamlit_app.py -q
```

The full test suite includes unit and integration checks for extraction, manipulation, conversion, OCR, document intelligence, generation, RAG, invalid inputs, downloads, and Streamlit navigation/AppTest workflows. `tests/fixtures/generate_fixtures.py` can regenerate the synthetic fixtures where necessary.

## Local model tests

These are opt-in so a regular test run does not require the external local services/model files:

```powershell
$env:PDF_APP_RUN_LIVE_OLLAMA = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_live_ollama.py -q
Remove-Item Env:PDF_APP_RUN_LIVE_OLLAMA

$env:PDF_APP_RUN_LIVE_HANDWRITING = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_ocr.py::test_live_trocr_recognizes_generated_handwriting tests\test_streamlit_app.py::test_handwriting_ui_runs_local_model_and_offers_download -q
Remove-Item Env:PDF_APP_RUN_LIVE_HANDWRITING
```

The Ollama check performs local inference and exercises citation and low-relevance refusal behavior. TrOCR tests perform CPU/GPU inference on a generated script-font fixture; the fixture is not human handwriting.

RAG's cached embedding model is exercised by the regular suite when its cache is present. It verifies embedding dimension, relevant-result ranking, and source metadata. A missing model cache or network may prevent the integration test from running.

## Streamlit startup and HTTP check

After AppTest, launch the app and check its local HTTP response:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py --server.headless true --server.port 8501
```

In another PowerShell window:

```powershell
(Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8501/_stcore/health).StatusCode
```

Stop the server with Ctrl+C in its terminal. The AppTest verifies each of the ten section routes and focused upload/download paths; the HTTP health endpoint is a startup smoke test, not a visual browser test.

## Latest recorded validation

Run on **2026-12-08** (final checks completed at 17:36 +05:30) in the project environment:

| Check | Result |
|---|---|
| Python compilation | Passed |
| Complete pytest suite | 74 passed, 3 skipped, 0 failed |
| Live Ollama answer/citation/refusal | 1 passed |
| Live TrOCR backend and Streamlit workflow | 2 passed |
| Runtime import availability | Feature/application imports passed |
| AppTest-only run | 14 passed, 1 opt-in test skipped |
| Ollama endpoint/model availability | Local endpoint responded; `llama3.2` was installed |
| Tesseract availability | Windows executable exists at the standard install path |
| Streamlit startup | Fresh process returned HTTP 200 from `/_stcore/health` on port 8507 |
| Theme | Runtime assertion confirmed all five exact Purple Frost color values |

The three skips in the regular suite are opt-in live tests; the live model checks were then run separately and passed. The dedicated AppTest-only run and fresh Streamlit HTTP health probe also passed. See [TEST_REPORT.md](../TEST_REPORT.md) for the consolidated record and limitations.

## Interpretation and limitations

- PyMuPDF currently emits a non-failing deprecation `FutureWarning` through the installed `fitz` compatibility import.
- Live TrOCR tests may trigger a Transformers/Hugging Face metadata check even when cached model files are used. A network retry/logging warning was observed after the test process completed; the inference tests themselves passed.
- Generated invoices, receipts, and handwriting images are test fixtures only. There are no consented real-world samples in the project.
- PDF-to-DOCX tests assert useful structure/content, not pixel-perfect rendering.
- Local model checks depend on Ollama, model weights, Tesseract, and machine resources; they should not be represented as cloud/service-independent tests.
