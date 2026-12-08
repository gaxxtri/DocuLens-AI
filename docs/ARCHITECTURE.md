# Architecture

## Application overview

The application is a single-entry-point Streamlit program. `app.py` sets page metadata, applies the shared theme, renders the sidebar navigation, and dispatches the selected section to its renderer in `ui/`. Page modules call feature-specific functions in `modules/`; shared validation, temporary-file, logging, and path helpers live in `utils/`.

```mermaid
flowchart TD
    Browser[Browser] --> App[app.py]
    App --> Theme[ui/theme.py and .streamlit/config.toml]
    App --> Sidebar[ui/sidebar.py]
    Sidebar --> Pages[ui/ page renderers]
    Pages --> Features[modules/ feature packages]
    Features --> Helpers[utils/]
    Pages --> Session[Streamlit session state]
    Pages --> Preview[Previews and Streamlit downloads]
    Features --> Local[Local libraries, binaries, and model services]
```

### Package responsibilities

| Path | Responsibility |
|---|---|
| `app.py` | Entrypoint, ten-section dispatcher, Settings and About pages |
| `ui/` | Sidebar and page presentation, upload controls, configuration, progress/status, previews, and downloads |
| `ui/components.py` | Shared page header, session upload activity tracking, and dashboard navigation callback |
| `ui/theme.py`, `.streamlit/config.toml` | Purple Frost palette and global Streamlit/CSS styling |
| `modules/extraction/` | Text, images, hyperlinks, tables, metadata, bookmarks, coordinates, vector graphics, annotations |
| `modules/manipulation/` | Merge/combine/split/page selection, rotate, crop, watermarks, protection, compression |
| `modules/conversion/` | TXT, DOCX, Excel, CSV, HTML, and raster image outputs |
| `modules/ocr/` | Printed OCR, image preprocessing, scanned-page detection, and TrOCR handwriting recognition |
| `modules/document_intelligence/` | Heuristic invoice/receipt extraction, form filling, document tables, and a compression helper |
| `modules/generation/` | Report, invoice, and interactive form PDF generation |
| `modules/rag/` | PDF ingestion, chunking, embeddings, FAISS index, retrieval, Ollama requests, and citations |
| `utils/` | PDF/page validation, temporary directories, output path helpers, logging, and custom exceptions |
| `config.py` | Loads `.env`, resolves paths/defaults, and creates runtime directories |
| `tests/` | Backend tests, external-service tests, Streamlit AppTest, and synthetic fixtures |

`modules/document_intelligence/compression.py` is a backend compression helper; the visible compression control is under **PDF Manipulation**.

## PDF processing workflow

Most feature pages receive a Streamlit `UploadedFile`, write its bytes into a temporary directory, validate the PDF, call a backend module, render a preview/result, and expose an in-memory Streamlit download. Uploaded bytes are not automatically copied into a permanent document database.

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant Temp as Temporary directory
    participant Validator as utils/validators.py
    participant Feature as PDF feature module
    User->>UI: Upload document and choose operation
    UI->>Temp: Write uploaded bytes
    UI->>Validator: Validate signature/path/page selection
    Validator-->>UI: Validated input or exception
    UI->>Feature: Process document
    Feature-->>UI: Output file/data
    UI-->>User: Preview, status, and download
    UI->>Temp: Remove working files at end of operation
```

Validation errors and processing exceptions are surfaced in the relevant UI page. The shared validator checks PDF signatures and page selections; selected features additionally guard against invalid bounds, unsupported rotation, missing passwords, and source overwrite.

### Extraction, manipulation, conversion, and generation

- Extraction returns structured text/page data, tables, metadata, hyperlinks, image files, or tabular metadata depending on the selected operation.
- Manipulation creates a new PDF or ZIP, validates page selections and options, and returns a download. Security uses pypdf encryption flags; those flags are not DRM.
- Conversion calls the corresponding backend converter. Image rendering uses PyMuPDF. DOCX conversion relies on the converter and post-processing helpers for page breaks/images; layout fidelity is not guaranteed.
- Generation creates report, invoice, or AcroForm-style PDF outputs using the generation modules.

## OCR pipeline

```mermaid
flowchart LR
    Input[PDF or image] --> Mode{OCR mode}
    Mode -->|Printed PDF| Render[PyMuPDF render at selected DPI]
    Mode -->|Printed image| Image[Load image]
    Mode -->|Scanned PDF| Detect[Detect image-based pages]
    Mode -->|Handwritten| Lines[Heuristic line segmentation]
    Render --> Preprocess[Optional preprocessing]
    Image --> Preprocess
    Detect --> Tesseract[Tesseract OCR when requested]
    Preprocess --> Tesseract
    Lines --> TrOCR[TrOCR local model]
    Tesseract --> Result[Text, confidence where available, download]
    TrOCR --> Result
```

- Printed OCR uses `pytesseract` and the configured/discovered Tesseract executable. PDF pages are rendered with PyMuPDF. The result can include word confidence and recognized-word counts.
- `modules/ocr/preprocessing.py` applies image preprocessing before recognition.
- `modules/ocr/scanned_pdf.py` identifies pages with little extractable text.
- Handwriting recognition segments an image into lines and calls `microsoft/trocr-small-handwritten`. The implementation selects CUDA when available and otherwise uses CPU. Its confidence is uncalibrated; line segmentation is heuristic.
- OCR quality depends on scan quality, language packs, and model behavior. Synthetic fixture checks do not establish real-world accuracy.

## RAG ingestion and question answering

The current Streamlit UI stores the active FAISS collection and chat history in Streamlit session state. The vector-store class has save/load methods, but the UI does not persist or restore the active collection.

```mermaid
flowchart TD
    PDFs[One or more uploaded PDFs] --> Ingest[Validate and extract text by page]
    Ingest --> Scanned{Scanned pages detected?}
    Scanned -->|Yes and fallback enabled| OCR[Tesseract OCR fallback]
    Scanned -->|No| Pages[Page text and metadata]
    OCR --> Pages
    Pages --> Chunk[Recursive chunks with overlap]
    Chunk --> Embed[Sentence Transformers embeddings]
    Embed --> FAISS[Normalized vectors in in-memory FAISS index]
    Question[User question and document scope] --> Search[Top-K similarity search]
    FAISS --> Search
    Search --> Threshold{Relevant results?}
    Threshold -->|No| Refusal[Return unavailable; do not call Ollama]
    Threshold -->|Yes| Prompt[Build prompt with source/page context]
    Prompt --> Ollama[Local Ollama HTTP API]
    Ollama --> Cite[Append any missing document/page citations]
    Cite --> Answer[Answer, source cards, expandable retrieved text]
```

### RAG stages

1. **Ingestion:** `modules/rag/ingestion.py` validates each PDF and extracts page text. When OCR fallback is enabled and scanned pages are detected, it runs OCR and substitutes text for the detected pages. Empty pages are dropped.
2. **Chunking:** `modules/rag/chunking.py` recursively splits page text using configured chunk size and overlap. Chunks retain source document name and page metadata.
3. **Embeddings:** `modules/rag/embeddings.py` wraps a Sentence Transformers model. Model-load errors are reported explicitly. The configured default is `sentence-transformers/all-MiniLM-L6-v2`.
4. **Indexing and retrieval:** `modules/rag/vector_store.py` normalizes document/query vectors and uses FAISS inner-product search. It preserves chunk text and metadata and supports document filtering. `modules/rag/retrieval.py` supplies the retrieval helper.
5. **Answering:** `modules/rag/qa.py` filters low-scoring results (default minimum `0.25`). If none remain, it returns an unavailable response without calling the LLM. Otherwise it sends retrieved context and the question to the LLM with a source-grounded system prompt.
6. **Citations:** `modules/rag/qa.py` appends document/page metadata if the generated answer omitted citations. `modules/rag/citations.py` formats source summaries. The UI displays source document/page/score and expandable retrieved text.
7. **Inference:** `modules/rag/llm.py` checks the local Ollama endpoint, lists models, and sends non-streaming generation requests. Network calls are restricted to the configured local Ollama host unless the user changes that setting.

## Configuration and runtime data

`config.py` reads these variables from the process environment or `.env`: `OLLAMA_HOST`, `OLLAMA_MODEL`, `EMBEDDING_MODEL`, `TESSERACT_CMD`, `MODEL_CACHE_DIR`, and `HANDWRITING_MODEL`. Defaults and safe values are listed in [.env.example](../.env.example).

- `data/models/` stores downloaded model caches.
- `data/vector_store/` is reserved for local vector data; the active UI index is currently session-memory only.
- `output/` is the configured output directory; most current page operations use temporary directories and Streamlit downloads.
- `.env`, downloaded weights, vector data, and generated outputs are excluded by `.gitignore`.
