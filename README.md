<p align="center">
  <img src="https://skillicons.dev/icons?i=python" alt="Python" width="56" height="56">
</p>

<h1 align="center">PDF Intelligence Platform</h1>

<p align="center">
 AI powered workspace to extract, transform, understand, and ask questions about PDF documents with RAG pipeline.
</p>

<p align="center">
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.12-a0d2eb?style=for-the-badge&logo=python&logoColor=222222" alt="Python 3.12"></a>
  <a href="https://streamlit.io/"><img src="https://img.shields.io/badge/Streamlit-UI-8458B3?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"></a>
  <a href="https://pymupdf.readthedocs.io/"><img src="https://img.shields.io/badge/PyMuPDF-PDF%20processing-d0bdf4?style=for-the-badge" alt="PyMuPDF"></a>
  <a href="https://github.com/facebookresearch/faiss"><img src="https://img.shields.io/badge/FAISS-Vector%20search-a28089?style=for-the-badge" alt="FAISS"></a>
  <a href="https://ollama.com/"><img src="https://img.shields.io/badge/Ollama-Local%20inference-a0d2eb?style=for-the-badge" alt="Ollama"></a>
  <a href="https://huggingface.co/"><img src="https://img.shields.io/badge/Hugging%20Face-Models-e5eaf5?style=for-the-badge" alt="Hugging Face"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-8458B3?style=for-the-badge" alt="MIT License"></a>
</p>

<p align="center">
  <a href="https://github.com/gaxxtri/PDF-Intelligence-Platform">Repository</a>
  &nbsp;·&nbsp;
  <a href="docs/USER_GUIDE.md">User guide</a>
  &nbsp;·&nbsp;
  <a href="docs/ARCHITECTURE.md">Architecture</a>
  &nbsp;·&nbsp;
  <a href="TEST_REPORT.md">Test report</a>
</p>

---

## Contents

- [Overview](#overview)
- [Capabilities](#capabilities)
- [Technology stack](#technology-stack)
- [Architecture](#architecture)
- [Screenshots](#screenshots)
- [Installation on Windows](#installation-on-windows)
- [Run the application](#run-the-application)
- [Using the platform](#using-the-platform)
- [Testing and verification](#testing-and-verification)
- [Known limitations](#known-limitations)
- [Documentation](#documentation)
- [License and acknowledgements](#license-and-acknowledgements)

## Overview

PDF Intelligence Platform is a Python and Streamlit application for common PDF workflows, OCR, document review, PDF generation, and retrieval-augmented question answering over one or more uploaded documents. Processing and model inference are designed to run locally; OCR and answer generation require their respective local tools and models.

### Project objectives

- Bring practical PDF extraction, editing, conversion, and creation tools together in one interface.
- Keep processing modular, with Streamlit pages calling dedicated backend modules.
- Make outputs reviewable and downloadable, preserving document and page source information where available.
- Support local OCR and source-grounded questions across multiple PDFs.

### Example use cases

- Extract text, images, tables, links, metadata, bookmarks, or annotations from reports.
- Reorder, combine, split, watermark, protect, or compress PDFs.
- Convert PDFs to text, DOCX, spreadsheets, HTML, and page images.
- Review OCR output, heuristic invoice/receipt fields, and form data.
- Generate reports, invoices, and fillable forms.
- Build a temporary multi-document collection and ask cited questions about its contents.

## Capabilities

| Area | Implemented features | Status and caveats |
|---|---|---|
| **PDF extraction** | Text from one or multiple PDFs; embedded images; hyperlinks; tables; metadata; bookmarks; text coordinates; vector graphics; annotations | Available with previews or downloadable results |
| **PDF manipulation** | Merge and combine; split; extract, remove, and reorder pages; rotate; crop; text/image watermarks; password permissions; compression | Available; PDF permission flags are not DRM |
| **PDF conversion** | TXT, DOCX, Excel, CSV, HTML, PNG, and JPEG | DOCX structure is useful but page-layout fidelity is partial |
| **Printed and scanned OCR** | Tesseract OCR for PDFs and images; scanned-page detection; preprocessing; OCR fallback for scanned pages during RAG ingestion | Requires Tesseract; recognition depends on scan quality and language data |
| **Handwriting OCR** | Line-level TrOCR recognition from uploaded images or rendered PDF pages | Partial: line segmentation is heuristic, confidence is uncalibrated, and real handwriting accuracy is unverified |
| **Document intelligence** | PDF form-field inspection/filling, table export, editable extraction results | Invoice and receipt parsing uses heuristics and needs human review |
| **Invoice and receipt extraction** | Candidate fields and line items, OCR fallback for scanned pages, manual correction and JSON download | Partial for unusual or scanned layouts; synthetic fixtures do not establish real-world accuracy |
| **PDF generation** | Reports, invoices, and interactive forms | Generated documents can be downloaded |
| **Multi-document RAG** | Page-aware ingestion, OCR fallback, recursive chunking, Sentence Transformers embeddings, FAISS retrieval, local Ollama answers, source citations, low-relevance refusal | Collection and conversation are session-local; Ollama and model setup required |
| **Dashboard and settings** | Ten navigation sections, upload activity, component status, quick text extraction, configuration information | Activity and collection state are session-local |

For the complete implementation inventory, see [FEATURE_STATUS.md](FEATURE_STATUS.md).

## Technology stack

Badges below identify the technologies used by the current implementation; they are not claims of support for every version or deployment target.

### 1. Programming language

[![Python](https://img.shields.io/badge/Python-3.12-a0d2eb?style=flat-square&logo=python&logoColor=222222)](https://www.python.org/)

### 2. Frontend and UI

[![Streamlit](https://img.shields.io/badge/Streamlit-UI-8458B3?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)

### 3. PDF processing

[![PyMuPDF](https://img.shields.io/badge/PyMuPDF-Rendering%20and%20extraction-d0bdf4?style=flat-square)](https://pymupdf.readthedocs.io/)
[![pypdf](https://img.shields.io/badge/pypdf-PDF%20manipulation-a28089?style=flat-square)](https://pypi.org/project/pypdf/)
[![pdfplumber](https://img.shields.io/badge/pdfplumber-Table%20extraction-e5eaf5?style=flat-square)](https://github.com/jsvine/pdfplumber)

### 4. OCR and computer vision

[![Tesseract](https://img.shields.io/badge/Tesseract-Printed%20OCR-a0d2eb?style=flat-square)](https://github.com/tesseract-ocr/tesseract)
[![OpenCV](https://img.shields.io/badge/OpenCV-Image%20preprocessing-8458B3?style=flat-square&logo=opencv&logoColor=white)](https://opencv.org/)
[![Transformers](https://img.shields.io/badge/Transformers-TrOCR-d0bdf4?style=flat-square)](https://huggingface.co/docs/transformers)

### 5. Document intelligence

[![Heuristic extraction](https://img.shields.io/badge/Invoice%20and%20receipt-Heuristic%20extraction-a28089?style=flat-square)](#known-limitations)
[![pypdf forms](https://img.shields.io/badge/PDF%20forms-Field%20inspection%20and%20filling-e5eaf5?style=flat-square)](https://pypi.org/project/pypdf/)

### 6. RAG and vector search

[![Sentence Transformers](https://img.shields.io/badge/Sentence%20Transformers-Embeddings-a0d2eb?style=flat-square)](https://www.sbert.net/)
[![FAISS](https://img.shields.io/badge/FAISS-Vector%20index-8458B3?style=flat-square)](https://github.com/facebookresearch/faiss)
[![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Model%20hub-d0bdf4?style=flat-square)](https://huggingface.co/)

### 7. Local LLM inference

[![Ollama](https://img.shields.io/badge/Ollama-Local%20model%20API-a28089?style=flat-square)](https://ollama.com/)

### 8. Data processing and export

[![pandas](https://img.shields.io/badge/pandas-Tabular%20data-e5eaf5?style=flat-square&logo=pandas)](https://pandas.pydata.org/)
[![ReportLab](https://img.shields.io/badge/ReportLab-PDF%20generation-a0d2eb?style=flat-square)](https://www.reportlab.com/)
[![python-docx](https://img.shields.io/badge/python--docx-DOCX%20export-8458B3?style=flat-square)](https://python-docx.readthedocs.io/)
[![XlsxWriter](https://img.shields.io/badge/XlsxWriter-Excel%20export-d0bdf4?style=flat-square)](https://xlsxwriter.readthedocs.io/)

### 9. Testing

[![pytest](https://img.shields.io/badge/pytest-Automated%20tests-a28089?style=flat-square&logo=pytest&logoColor=white)](https://pytest.org/)
[![Streamlit AppTest](https://img.shields.io/badge/Streamlit-AppTest-e5eaf5?style=flat-square&logo=streamlit)](https://docs.streamlit.io/develop/concepts/app-testing)

The Purple Frost palette is **Ice Cold** `#a0d2eb`, **Freeze Purple** `#e5eaf5`, **Medium Purple** `#d0bdf4`, **Purple Pain** `#8458B3`, and **Heavy Purple** `#a28089`.

## Architecture

The Streamlit interface dispatches to feature-specific UI pages and backend modules. OCR and document intelligence are separate workflows; RAG ingestion extracts page text and can call OCR for scanned pages. Retrieved chunks retain source metadata through answer generation and citation rendering.

```mermaid
flowchart TD
    User[User] --> UI[Streamlit UI and ten navigation sections]
    UI --> PDF[PDF feature modules]
    PDF --> Extraction[Extraction, manipulation, conversion, generation]
    PDF --> OCR[Printed OCR and scanned-page detection]
    PDF --> DI[Invoice, receipt, table, and form workflows]
    UI --> Ingest[RAG PDF ingestion]
    Ingest --> Text[Page text and source metadata]
    Ingest -->|Scanned-page fallback when enabled| OCR
    OCR --> Text
    Text --> Chunk[Recursive chunking]
    Chunk --> Embed[Sentence Transformers embeddings]
    Embed --> FAISS[FAISS vector index]
    Question[User question] --> Retrieve[Similarity retrieval and relevance threshold]
    FAISS --> Retrieve
    Retrieve -->|Relevant context| Ollama[Configured Ollama model]
    Ollama --> Cite[Attach source and page citations]
    Cite --> Answer[Cited answer in chat]
    Retrieve -->|No relevant context| Refusal[Unavailable response without LLM call]
    UI --> Output[Preview and Streamlit download]
    Extraction --> Output
    DI --> Output
    Answer --> Output
```

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for module responsibilities, data flow, and configuration details.

## Screenshots

No final application screenshots are currently checked into the repository. Test fixture images are not UI screenshots, so no image previews are fabricated or linked here. The manual capture list is in [docs/SCREENSHOTS.md](docs/SCREENSHOTS.md).

## Installation on Windows

### 1. Clone and create a virtual environment

Use Python 3.12 and PowerShell:

```powershell
git clone https://github.com/gaxxtri/PDF-Intelligence-Platform.git
Set-Location PDF-Intelligence-Platform
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

If PowerShell blocks activation, enable it for this terminal process:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Install Tesseract OCR

Printed OCR and scanned-page OCR fallback require the Tesseract executable:

```powershell
winget install --id UB-Mannheim.TesseractOCR --exact
& "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
```

The app checks `TESSERACT_CMD`, then `PATH`, then the standard Windows installation path. For a custom location, set `TESSERACT_CMD` in `.env`, for example:

```dotenv
TESSERACT_CMD=C:\Program Files\Tesseract-OCR\tesseract.exe
```

### 3. Install Ollama and the chat model

RAG answer generation uses the configured Ollama HTTP API. The default host is `http://localhost:11434`, and the default model is `llama3.2`.

```powershell
winget install --id Ollama.Ollama --exact
ollama pull llama3.2
ollama list
```

Ollama may start its service automatically. If it is not responding, run `ollama serve` in another PowerShell window.

### 4. Embedding and handwriting models

The default embedding model is `sentence-transformers/all-MiniLM-L6-v2`. It is downloaded on first use and cached under `data/models/embeddings`. Handwriting OCR uses `microsoft/trocr-small-handwritten`, cached under `data/models/handwriting`; model loading may download weights on first use and can be slow on CPU.

Available configuration variables are listed in [.env.example](.env.example): `OLLAMA_HOST`, `OLLAMA_MODEL`, `EMBEDDING_MODEL`, `TESSERACT_CMD`, `MODEL_CACHE_DIR`, and `HANDWRITING_MODEL`. Restart Streamlit after changing `.env`.

## Run the application

From the project directory:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open the local address printed by Streamlit, normally `http://localhost:8501`.

## Using the platform

| Section | Typical workflow |
|---|---|
| **Dashboard** | Upload a PDF for quick text extraction, view session activity and local component status, or open a feature card. |
| **PDF Extraction** | Select text, multiple-PDF text, images, links, tables, metadata, bookmarks, coordinates, graphics, or annotations; inspect results and download supported formats. |
| **PDF Manipulation** | Upload one or more PDFs, select an operation and page controls, run it, then download the resulting PDF or ZIP. |
| **PDF Conversion** | Choose TXT, DOCX, Excel, CSV, HTML, or images; upload a PDF, optionally choose pages, convert, and download. |
| **OCR Processing** | Choose printed text, scanned PDF, or handwriting; upload a PDF/image, run recognition, review output, and download text. |
| **Document Intelligence** | Extract and review invoice/receipt candidates, export tables, or inspect/fill PDF form fields. Correct heuristic results before using them. |
| **PDF Generation** | Enter report or invoice details, or define form fields; generate and download the PDF. |
| **RAG Chat Assistant** | Upload multiple PDFs, build a collection, choose document scope and RAG settings, ask questions, and inspect cited source pages and retrieved context. |
| **Settings** | Review environment variable names and default configuration; edit `.env` and restart the app to change settings. |
| **About** | Review application purpose and processing caveats. |

RAG collections and chat history are held in Streamlit session state and are not restored in a later session. See the [step-by-step user guide](docs/USER_GUIDE.md).

## Testing and verification

Run the local checks from PowerShell:

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py config.py ui modules utils tests
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest tests\test_streamlit_app.py -q
```

Live checks are opt-in and require local model services/caches:

```powershell
$env:PDF_APP_RUN_LIVE_OLLAMA = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_live_ollama.py -q

$env:PDF_APP_RUN_LIVE_HANDWRITING = "1"
.\.venv\Scripts\python.exe -m pytest tests\test_ocr.py::test_live_trocr_recognizes_generated_handwriting tests\test_streamlit_app.py::test_handwriting_ui_runs_local_model_and_offers_download -q
```

### Latest verified results

Validation on **2026-12-08** in the project environment:

- Full suite: **74 passed, 3 skipped, 0 failed**.
- Streamlit AppTest: **14 passed, 1 opt-in live test skipped**.
- Live local model checks: **1 Ollama test and 2 TrOCR tests passed**.
- Compilation, feature imports, exact palette assertion, and `pip check`: **passed**.
- Fresh Streamlit startup health endpoint: **HTTP 200**.

The standard suite skips opt-in live tests, which were run separately. OCR, invoice/receipt, handwriting, and conversion fixtures are synthetic and verify selected behavior and output structure; they do **not** establish accuracy on real-world documents. See [docs/TESTING.md](docs/TESTING.md) and [TEST_REPORT.md](TEST_REPORT.md) for details.

## Known limitations

The following four areas remain **PARTIAL**:

1. **DOCX layout fidelity:** text and useful structure are tested, but arbitrary page layout, columns, typography, and image placement are not guaranteed.
2. **Invoice extraction:** heuristic parsing may need correction on unusual layouts and scanned invoices; scanned input depends on OCR. No representative real invoices were used for accuracy validation.
3. **Receipt extraction:** heuristic parsing may need correction on unusual layouts and scanned receipts; scanned input depends on OCR. No representative real receipts were used for accuracy validation.
4. **Real-world handwriting recognition:** the tested TrOCR path uses heuristic line segmentation and uncalibrated confidence. A generated script-font fixture is not human handwriting evaluation.

Other considerations: printed OCR depends on scan quality and Tesseract language data; PDF permission restrictions are not DRM; model downloads require network access and disk space; there is no production authentication or multi-user isolation; active RAG collections are not persisted by the UI.

## Documentation

- [Architecture](docs/ARCHITECTURE.md)
- [User guide](docs/USER_GUIDE.md)
- [Testing guide](docs/TESTING.md)
- [Feature status](FEATURE_STATUS.md)
- [Test report](TEST_REPORT.md)
- [Changelog](CHANGELOG.md)
- [Screenshot capture checklist](docs/SCREENSHOTS.md)
- [Final project summary](FINAL_PROJECT_SUMMARY.md)

## License and acknowledgements

This project is distributed under the [MIT License](LICENSE), copyright © 2026 gaxxtri. See each dependency's own license for its terms.

Built with Streamlit, PyMuPDF, pypdf, pdfplumber, Tesseract, OpenCV, PyTorch, Transformers, Sentence Transformers, FAISS, Ollama, pandas, and ReportLab.

<p align="center">
  Made for thoughtful, source-aware PDF workflows.
  <br>
  <a href="https://github.com/gaxxtri/PDF-Intelligence-Platform">PDF Intelligence Platform on GitHub</a>
</p>
