# User Guide

Start the application from the project root using the virtual environment:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Select one of the ten sections from the sidebar. Most tools ask you to upload a PDF, choose an operation, review an on-page result, then download the output. The app generally processes working files in temporary directories.

## Dashboard

1. Use **Start with a PDF** to upload one PDF.
2. Select **Extract text** to preview page-labelled text and download a TXT file.
3. Use **Your workspace** cards to open a feature module, or choose it in the sidebar.
4. Review the current session's PDF activity, indexed collection/chunk counts, and local OCR/Ollama/embedding/RAG status.

The dashboard records PDF name, size, and upload time for the current Streamlit session; it does not retain the uploaded file contents as a document library.

## PDF Extraction

Choose a feature from the **Feature** selector, then upload the requested PDF(s):

- **Text:** Upload one PDF. Expand a page to inspect its text; download page-labelled TXT.
- **Multiple PDFs (text):** Upload more than one PDF. Results are grouped by filename and page; download one TXT.
- **Images:** Extract embedded images, inspect their page labels, and download a ZIP.
- **Hyperlinks:** Review link data and download CSV.
- **Tables:** Inspect each detected table and download CSV or Excel.
- **Metadata:** Review extracted PDF metadata and download JSON.
- **Bookmarks:** Inspect the table of contents/bookmark destinations and download CSV.
- **Coordinates:** Choose words or blocks, then inspect/download the coordinate table as CSV.
- **Vector graphics:** Inspect extracted drawing/path data and download CSV.
- **Annotations:** Inspect annotation data and download CSV.

## PDF Manipulation

Select an operation and provide the PDF(s) and controls requested by that operation:

| Operation | Inputs and output |
|---|---|
| Merge | Upload multiple PDFs in order; merge and download one PDF |
| Combine selected pages | Upload PDFs in output order and enter page selections for each |
| Split | Upload one PDF; download a ZIP containing one PDF per page |
| Remove pages | Enter page numbers/ranges to remove; download the remaining pages |
| Selected pages | Enter page numbers/ranges to extract |
| Reorder | Enter the desired page order |
| Rotate | Select pages and 90/180/270 degrees |
| Crop | Select pages and enter left, bottom, right, and top bounds; inspect the preview |
| Text watermark | Enter text, page selection, opacity, and rotation |
| Image watermark | Upload an image and set page selection, opacity, and rotation |
| Security | Set a password and choose printing/copying/modification flags |
| Compression | Upload and compress a PDF; inspect the reported compression percentage |

Use the operation's download button to save the generated file. Password permission settings are not strong DRM and are not enforced by every PDF reader.

## PDF Conversion

1. Select the target format: TXT, DOCX, Excel, CSV, HTML, or Images.
2. Upload a PDF.
3. Choose page selection when required; blank or “All pages” uses all pages.
4. For images, select PNG or JPEG.
5. Select **Convert**, inspect the output where shown, and download each resulting file.

Excel/CSV conversions export detected tables. PDF-to-DOCX is not a pixel-faithful layout conversion.

## OCR Processing

Choose **Printed text**, **Scanned PDF**, or **Handwritten text**, then upload a PDF or supported image:

- **Printed text:** For PDF input, set rendering DPI and run OCR. For an image, run OCR directly. Results may include recognition confidence and word counts.
- **Scanned PDF:** View the pages detected as image-based. OCR text can be recognized by selecting Printed text; RAG ingestion also uses the OCR fallback for detected scanned pages.
- **Handwritten text:** Run recognition on a PDF/image using local TrOCR. Inspect all text and warnings; download recognized text.

Printed OCR requires Tesseract. Handwriting recognition may download the model on first use and can be slow on CPU. The model's confidence is not calibrated.

## Document Intelligence

1. Choose Invoice extraction, Receipt extraction, Tables to Excel, or PDF form fields.
2. Upload a PDF.
3. For invoices/receipts, inspect warnings and raw text, review/edit extracted fields, and correct line items in the table editor.
4. Download the corrected JSON after review.
5. For **Tables to Excel**, export detected tables and download the workbook.
6. For **PDF form fields**, inspect the discovered field names, enter values, select **Fill form**, and download the filled PDF when fields are available.

Invoice and receipt parsing is heuristic. Treat all extracted values as suggestions and verify them against the source document.

## PDF Generation

Choose a document type:

- **Report:** Set the title and report content, generate, and download the PDF.
- **Invoice:** Enter invoice number/date, seller, buyer, and total; generate and download the PDF.
- **Blank form:** Provide one field name per line, generate, and download the fillable PDF.

## RAG Chat Assistant

1. Confirm the embedding model is available. The first collection build may download it.
2. Upload one or more PDFs in **Build your document collection**.
3. Select **Build document collection** and wait for the indexed chunk count.
4. Adjust **Chunk size**, **Chunk overlap**, and **Top-K** in the sidebar's **RAG configuration** expander before building or querying.
5. Use **Question scope** to include the desired uploaded documents.
6. Ask a question in the chat input. The app retrieves relevant chunks and asks the selected local Ollama model to answer from that context.
7. Review source document/page/score and expand **Sources and retrieved context** to inspect retrieved text.
8. Download the answer history if needed, or clear the chat.

Only sufficiently relevant results are sent to the model. When retrieval finds no sufficiently relevant source, the app returns an unavailable response without calling Ollama. A collection and chat history are held in Streamlit session state; they are not durable across sessions.

## Settings

The Settings page displays the local service/model environment variable names and default values. To change them:

1. Stop Streamlit.
2. Edit the corresponding value in `.env`.
3. Start Streamlit again.

The configuration keys are `OLLAMA_HOST`, `OLLAMA_MODEL`, `EMBEDDING_MODEL`, `TESSERACT_CMD`, `MODEL_CACHE_DIR`, and `HANDWRITING_MODEL`. Do not put credentials in the example file or commit `.env`.

## About

The About page summarizes local processing and caveats. Refer to [ARCHITECTURE.md](ARCHITECTURE.md) for implementation detail and [README.md](../README.md) for installation/troubleshooting.
