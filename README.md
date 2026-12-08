# PDF Intelligence Platform

A local-first Streamlit workspace for extracting, transforming, reviewing, and querying PDF documents. PDF operations run locally; optional OCR and RAG workflows use locally installed Tesseract and Ollama services.

## Project objectives

- Keep document processing and model inference on the user's machine.
- Provide focused PDF extraction, manipulation, conversion, OCR, generation, and document-review workflows.
- Make outputs downloadable and preserve page/document source metadata where supported.
- Offer retrieval-grounded question answering across multiple uploaded PDFs.
- Keep processing code separated from the Streamlit presentation layer and exercise it with automated tests.

## Key capabilities

| Area | Features | Implementation status |
|---|---|---|
| PDF extraction | Text (single or multiple files), images, hyperlinks, tables, metadata, bookmarks, coordinates, vector graphics, annotations | Implemented; automated fixture coverage |
| PDF manipulation | Merge, combine selected pages, split, remove/reorder/extract pages, rotate, crop, watermarks, password protection, compression | Implemented; automated fixture coverage |
| PDF conversion | TXT, DOCX, Excel, CSV, HTML, PNG, JPEG | Implemented; DOCX layout fidelity is partial |
| OCR | Printed/scanned PDF and image OCR, scanned-page detection, preprocessing, line-level TrOCR handwriting | Printed OCR tested with Tesseract; handwriting recognition is partial and needs real handwriting evaluation |
| Document intelligence | Heuristic invoice/receipt extraction and correction, table export, PDF form inspection/filling | Invoice/receipt extraction is partial and requires human review |
| PDF generation | Reports, invoices, fillable forms | Implemented; generated fixture coverage |
| RAG assistant | Multi-PDF ingestion, OCR fallback, chunking, local embeddings, FAISS retrieval, Ollama answers, source citations, low-relevance refusal | Implemented; mock and local integration tests |
| Dashboard | Session activity, local component status, module navigation, quick PDF text extraction/download | Implemented; Streamlit AppTest coverage |

See [FEATURE_STATUS.md](FEATURE_STATUS.md) for the full feature-by-feature inventory and test references.

## Technology stack

- Python 3.12 and Streamlit
- PyMuPDF, pypdf, pdfplumber, pandas, ReportLab, python-docx, XlsxWriter, openpyxl
- Tesseract OCR, pytesseract, OpenCV, Pillow
- PyTorch, Transformers, SentencePiece, Sentence Transformers
- FAISS CPU for vector similarity search
- Ollama's local HTTP API, called through `requests`
- pytest and Streamlit AppTest

The Purple Frost theme uses the five required colors in [.streamlit/config.toml](.streamlit/config.toml) and [ui/theme.py](ui/theme.py). Inter is preferred when available locally; the app falls back to the browser's sans-serif fonts.

## Screenshots

No final application screenshots are currently checked into the project. Test fixture images are not application screenshots, so no screenshot references are fabricated. See [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md) for a manual capture checklist.

## Architecture

The Streamlit entry point dispatches the selected sidebar section to a UI module. UI modules call the separate backend feature modules and use temporary directories for uploaded and generated working files. The RAG flow preserves document and page metadata through retrieval and citation rendering.

```mermaid
flowchart LR
    User --> Streamlit[Streamlit app and UI]
    Streamlit --> UI[ui/ page modules]
    UI --> Processing[modules/ PDF, OCR, document intelligence]
    UI --> RAG[modules/rag]
    Processing --> Utilities[utils/ validation and temporary files]
    RAG --> Embeddings[Sentence Transformers]
    RAG --> Index[FAISS in session]
    RAG --> Ollama[Local Ollama API]
    UI --> Downloads[Streamlit previews and downloads]
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for module responsibilities and detailed processing diagrams.

Release notes and verification: [CHANGELOG.md](CHANGELOG.md), [TEST_REPORT.md](TEST_REPORT.md), and [FINAL_PROJECT_SUMMARY.md](FINAL_PROJECT_SUMMARY.md).

## Project structure

```text
pdf_app/
├── app.py
├── config.py
├── requirements.txt
├── .env.example
├── .streamlit/
│   └── config.toml
├── ui/                         # Dashboard, navigation, shared UI and feature pages
├── modules/
│   ├── extraction/
│   ├── manipulation/
│   ├── conversion/
│   ├── ocr/
│   ├── document_intelligence/
│   ├── generation/
│   └── rag/
├── utils/                      # PDF validation, temporary files, logging and helpers
├── tests/                      # Unit, integration and Streamlit AppTest coverage
│   └── fixtures/               # Small synthetic PDF/image fixtures
├── docs/                       # Architecture, user guide, testing and screenshots checklist
├── data/
│   ├── models/                 # Downloaded local model caches (ignored by Git)
│   └── vector_store/           # Reserved for local vector data (ignored by Git)
├── output/                     # Local output directory (ignored by Git)
└── sample_documents/           # Optional user-provided documents
```

`config.py` creates the local data, output, model-cache, and vector-store directories when imported. Feature pages generally process files in temporary directories; the dashboard tracks only document names/sizes/timestamps in Streamlit session state.

## Installation on Windows

Open PowerShell and change to the project directory:

```powershell
Set-Location "$env:USERPROFILE\OneDrive\Desktop\pdf_app"
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, allow it for the current process only:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

You can run commands without activating the environment by using `.\.venv\Scripts\python.exe`.

### Tesseract OCR

Printed OCR and scanned-page OCR fallback require the Tesseract executable. Install the Windows build and verify it:

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
```

The app checks the configured `TESSERACT_CMD`, then the executable on `PATH`, then the standard Windows installation path. For a custom install, set `TESSERACT_CMD` in `.env` to the full executable path. OCR results depend on image quality, resolution, and installed language data.

### Ollama and llama3.2

RAG answer generation requires the Ollama service and an installed local model. Install Ollama, pull the default model, and verify it:

```powershell
winget install --id Ollama.Ollama --exact
ollama pull llama3.2
ollama list
```

Ollama normally starts its local service after installation. If the app reports that Ollama is unavailable, run `ollama serve` in a separate PowerShell window. Defaults are `OLLAMA_HOST=http://localhost:11434` and `OLLAMA_MODEL=llama3.2`.

### Embedding model

RAG uses `sentence-transformers/all-MiniLM-L6-v2`. The model is downloaded on first use and cached under `data/models/embeddings` by default. Change `EMBEDDING_MODEL` or `MODEL_CACHE_DIR` in `.env` to use another compatible model/cache location. The embedding model and vector index are local; the current UI collection is held in Streamlit session state and is not restored after the session ends.

To pre-download and check the embedding model:

```powershell
.\.venv\Scripts\python.exe -c "from config import EMBEDDING_CACHE_DIR; from modules.rag.embeddings import EmbeddingModel; print(len(EmbeddingModel(cache_dir=EMBEDDING_CACHE_DIR).embed_query('local model check')))"
```

### Handwriting OCR model

Handwriting OCR uses `microsoft/trocr-small-handwritten` with PyTorch, Transformers, and SentencePiece. Its first use downloads model files under `data/models/handwriting`; subsequent runs can use the local cache. The implementation selects CUDA when available and otherwise runs on CPU. CPU inference can be slow. This line-level model's confidence is not calibrated.

## Launch the application

From the project directory:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local URL printed by Streamlit, normally `http://localhost:8501`. Use the sidebar to select any of the ten sections.

## Using the application

- **Dashboard:** Drop a PDF for quick text extraction and download, view real session/index counts and local service status, or open a feature card. Session history records PDF names, sizes, and last-uploaded times, not file contents.
- **PDF Extraction:** Select text, multiple-PDF text, images, hyperlinks, tables, metadata, bookmarks, coordinates, vector graphics, or annotations. Upload the requested PDF(s), inspect the result, and use the offered TXT/CSV/Excel/JSON/ZIP downloads.
- **PDF Manipulation:** Choose an operation, upload the required PDF(s), set page/operation controls, run the action, preview where provided, and download the output. Security permissions are not strong DRM.
- **PDF Conversion:** Select TXT, DOCX, Excel, CSV, HTML, or images; upload a PDF; choose pages if needed; convert and download. DOCX output is not guaranteed to preserve exact layout.
- **OCR Processing:** Choose printed text, scanned PDF, or handwritten text. Upload a PDF or image. Printed/scanned OCR requires Tesseract; handwriting requires the TrOCR model. Review the output and download recognized text.
- **Document Intelligence:** Choose invoice extraction, receipt extraction, tables to Excel, or PDF form fields. Review the extracted data and warnings. Invoice/receipt fields are heuristics; correct them before downloading the JSON.
- **PDF Generation:** Choose Report, Invoice, or Blank form, complete the inputs, generate the document, and download the PDF.
- **RAG Chat Assistant:** Upload one or more PDFs and build a collection. The app extracts text page-by-page, applies OCR fallback to detected scanned pages when available, and indexes chunks. Set chunk size/overlap and Top-K in the sidebar. Restrict question scope with the collection selector, then ask a question. Answers show retrieved document/page citations and expandable context; questions without sufficiently relevant sources are refused. Conversation and collection state are session-local.
- **Settings:** Shows the environment variables used to configure local services. Edit `.env` and restart Streamlit to apply changes.
- **About:** Summarizes the local-first design and processing caveats.

More detailed steps and all available operation choices are in [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

## Testing

Use the project virtual environment:

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py config.py ui modules utils tests
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests\test_streamlit_app.py -q
```

Opt-in live model checks require their local services/model caches:

```powershell
$env:PDF_APP_RUN_LIVE_OLLAMA = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_live_ollama.py -q

$env:PDF_APP_RUN_LIVE_HANDWRITING = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_ocr.py::test_live_trocr_recognizes_generated_handwriting tests\test_streamlit_app.py::test_handwriting_ui_runs_local_model_and_offers_download -q
```

The test fixtures are synthetic and intended to test code paths and expected output structures. They do **not** establish OCR, invoice/receipt, handwriting, or conversion accuracy on real-world documents. See [docs/TESTING.md](docs/TESTING.md) and [TEST_REPORT.md](TEST_REPORT.md) for the current run.

## Known limitations

- Invoice and receipt extraction uses deterministic text/regex heuristics. It requires review and correction; real-document accuracy has not been established.
- TrOCR is line-level, uses heuristic line segmentation, and has no calibrated confidence. Generated script-font tests are not human handwriting evaluation.
- PDF-to-DOCX conversion cannot guarantee page layout, column, image placement, or typography fidelity.
- Printed OCR quality depends on scan quality and Tesseract language configuration.
- PDF permission restrictions may not be enforced by every reader and should not be treated as DRM.
- Ollama, Tesseract, and model files are external local prerequisites; initial model downloads require network access and disk space.
- The RAG conversation and in-memory collection are session-local; the vector store has backend save/load methods but the Streamlit workflow does not persist or restore the active collection.
- No production authentication, multi-user isolation, or cloud storage is implemented.
- No license file is currently included; add a license before redistributing the project.

## Troubleshooting

| Symptom | Checks |
|---|---|
| Tesseract not found | Run `& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version`; verify `TESSERACT_CMD` or `PATH`; restart Streamlit after editing `.env`. |
| Ollama unavailable | Run `ollama list`; start `ollama serve`; verify `OLLAMA_HOST` and that the configured model is installed. |
| Ollama has no models | Run `ollama pull llama3.2`; check `OLLAMA_MODEL` in `.env`. |
| Embedding/model download fails | Check network access, model identifier and disk space; inspect `MODEL_CACHE_DIR`. Pre-download the embedding model with the command above. |
| TrOCR fails to load | Confirm PyTorch, Transformers, and SentencePiece are installed; check network access or the local handwriting cache. The UI displays model-load errors. |
| FAISS import fails | Use the project Python 3.12 virtual environment and reinstall `faiss-cpu` from `requirements.txt`. |
| Invalid/encrypted PDF | Try a valid, readable PDF. Some operations cannot open encrypted files without a password. |
| Test uses missing fixtures | Run `.\.venv\Scripts\python.exe tests\fixtures\generate_fixtures.py`. The checked-in lightweight fixtures may also be used directly. |

## Future improvements

- Validate the heuristic extraction and OCR workflows against consented, representative real documents.
- Improve DOCX layout/image-position recovery and add visual regression fixtures.
- Add durable, per-user RAG collections/conversations with explicit storage controls.
- Add optional document deletion/retention controls and UI progress for long-running local model operations.
- Add packaging, license selection, and a documented release workflow after the repository remote is configured.

## License and acknowledgements

There is no `LICENSE` file in the current project; licensing remains to be decided. The application uses open-source projects including Streamlit, PyMuPDF, pypdf, pdfplumber, Tesseract, PyTorch/Transformers, Sentence Transformers, FAISS, Ollama, pandas, and ReportLab. See their respective project licenses before redistribution.
