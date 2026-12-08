# Screenshot capture checklist

No final application screenshots were found in the repository. The PNG files under `tests/fixtures/` are synthetic test inputs, not UI screenshots, and are not linked from the README.

Capture screenshots manually from a running Streamlit application and place approved images in `docs/assets/`. Avoid showing private document contents, local usernames, filesystem paths, or environment configuration. Suggested set:

1. **Dashboard** — welcome header, upload panel, overview metrics, and feature cards.
2. **PDF Extraction** — extracted text preview and download control using a non-sensitive fixture.
3. **PDF Manipulation** — page-operation controls and a generated output preview/download.
4. **PDF Conversion** — target-format controls and output/download.
5. **OCR Processing** — recognized sample text, status, and download without personal data.
6. **Document Intelligence** — reviewed invoice/receipt fields clearly identified as a synthetic example.
7. **PDF Generation** — generated report or form preview.
8. **RAG Chat Assistant** — question, answer, source citation, expandable context, and collection state using a synthetic document.
9. **Settings/About** — configuration labels without any secret or private value.
10. **Responsive layout** — dashboard and a feature page at a narrow viewport, confirming the sidebar and cards remain usable.

Only add README image links after the corresponding image files have actually been captured and reviewed.
