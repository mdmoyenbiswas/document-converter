# API and Component Reference

This document describes all publicly accessible HTTP APIs exposed by the Flask application in `app.py` as well as the reusable conversion utilities defined in `converters.py`. It includes input requirements, return values, error semantics, and runnable examples so you can integrate or extend the service confidently.

---

## Running the Service

- Install project dependencies (see project README or requirements).
- Start the Flask app (default port `5000`): `python app.py`
- All HTTP examples below assume the service is reachable at `http://localhost:5000`.
- Responses that represent generated files are returned as direct downloads; use `curl --output` or similar flags to capture the result.

---

## HTTP API Endpoints

### `GET /`
- **Purpose**: Serve the single-page application entry point from the `static` folder.
- **Response**: HTML document. This is primarily for browsers and not covered by most API integrations.

### `GET /<path:filename>`
- **Purpose**: Serve arbitrary static assets located under the `static` directory.
- **Response**: Binary asset matching the requested file.
- **Notes**: Use cautiously—there is no directory listing or access control.

### `POST /api/convert`
- **Purpose**: Convert a single uploaded file between supported formats.
- **Request**: `multipart/form-data`
  - `file` (**required**): Binary payload to convert.
  - `conversion_type` (**required**): One of  
    `image_to_pdf`, `word_to_pdf`, `pdf_to_images`, `pdf_to_image`, `pdf_to_word`, `pdf_to_excel`, `pdf_to_ppt`, `excel_to_pdf`, `ppt_to_pdf`.
- **Success Response**: Converted file stream with appropriate filename (`Content-Disposition` attachment).
- **Error Codes**:
  - `400`: Missing file, unsupported type, or invalid conversion type.
  - `500`: Conversion failure.
  - `501`: Conversion path implemented but marked as requiring additional setup (`excel_to_pdf`, `ppt_to_pdf`).
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/convert \
    -F "file=@/path/image.png" \
    -F "conversion_type=image_to_pdf" \
    --output converted.pdf
  ```
- **Dependencies**:
  - Image conversions require Pillow and ReportLab.
  - PDF conversions rely on PyPDF2, pdf2image (Poppler), python-docx, openpyxl, or python-pptx depending on the selected conversion.

### `POST /api/merge`
- **Purpose**: Merge multiple PDF files into a single document.
- **Request**: `multipart/form-data`
  - `files` (**required**): Two or more PDF uploads (`files=@file1.pdf`, `files=@file2.pdf`, ...).
- **Success Response**: Downloadable `merged.pdf`.
- **Error Codes**:
  - `400`: Fewer than two PDFs provided or unsupported file type.
  - `500`: Merge failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/merge \
    -F "files=@/path/one.pdf" \
    -F "files=@/path/two.pdf" \
    --output merged.pdf
  ```

### `POST /api/compress`
- **Purpose**: Compress a PDF to reduce file size.
- **Request**: `multipart/form-data`
  - `file` (**required**): PDF to compress.
  - `level` (optional): Compression level hint (`low`, `medium`, `high`). Currently used for future extension; all levels trigger the same algorithm.
- **Success Response**: Downloadable `compressed_<original>` PDF.
- **Error Codes**:
  - `400`: Missing or non-PDF file.
  - `500`: Compression failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/compress \
    -F "file=@/path/report.pdf" \
    -F "level=high" \
    --output compressed_report.pdf
  ```

### `POST /api/rearrange`
- **Purpose**: Reorder pages of a PDF.
- **Request**: `multipart/form-data`
  - `file` (**required**): PDF to rearrange.
  - `order` (**required**): JSON array of zero-based page indices in the desired order. Example: `[2,0,1]`.
- **Success Response**: Downloadable `rearranged_<original>` PDF.
- **Error Codes**:
  - `400`: Missing file, non-PDF file, or malformed `order`.
  - `500`: Rearrangement failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/rearrange \
    -F "file=@/path/manual.pdf" \
    -F 'order=[2,0,1]' \
    --output manual_reordered.pdf
  ```

### `POST /api/pdf-pages`
- **Purpose**: Return the page indices of an uploaded PDF.
- **Request**: `multipart/form-data`
  - `file` (**required**): PDF file.
- **Success Response**: JSON `{ "pages": [0, 1, 2, ...] }`.
- **Error Codes**:
  - `400`: Missing file.
  - `500`: Unable to read the PDF.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/pdf-pages \
    -F "file=@/path/document.pdf"
  ```

### `POST /api/create-pdf`
- **Purpose**: Generate a styled PDF document from HTML-like content.
- **Request**: `application/x-www-form-urlencoded` or `multipart/form-data`
  - `content` (**required**): HTML snippet to render. `<div>` tags are treated as paragraphs, and `<br>` tags are normalized.
- **Success Response**: Downloadable `document.pdf`.
- **Error Codes**:
  - `400`: Missing content.
  - `500`: PDF creation error.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/create-pdf \
    -F 'content=<h1>Report</h1><p>Hello!</p>' \
    --output report.pdf
  ```

### `POST /api/doc-content`
- **Purpose**: Extract paragraph content from a Word document as HTML.
- **Request**: `multipart/form-data`
  - `file` (**required**): `.docx` file.
- **Success Response**: JSON `{ "content": "<p>First paragraph</p>..." }`.
- **Error Codes**:
  - `400`: Missing file.
  - `500`: Extraction failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/doc-content \
    -F "file=@/path/letter.docx"
  ```

### `POST /api/save-doc`
- **Purpose**: Persist edited HTML content to a Word document.
- **Request**: `application/x-www-form-urlencoded` or `multipart/form-data`
  - `content` (**required**): HTML markup.
  - `filename` (optional): Desired `.docx` filename (default `document.docx`).
- **Success Response**: Downloadable `edited_<filename>` Word document.
- **Error Codes**:
  - `400`: Missing content.
  - `500`: Save failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/save-doc \
    -F 'content=<p>Updated text</p>' \
    -F 'filename=my-doc.docx' \
    --output edited_my-doc.docx
  ```

### `POST /api/sign`
- **Purpose**: Placeholder for PDF signature support.
- **Request**: `multipart/form-data`
  - `file` (**required**): PDF to sign.
  - `signature` (optional): Signature payload (currently unused).
- **Response**: JSON message indicating the feature is pending (`501` status).

### `POST /api/save-edited-pdf`
- **Purpose**: Create a PDF replicating the exact layout of provided content (text positioning, placeholders).
- **Request**: `application/x-www-form-urlencoded` or `multipart/form-data`
  - `content` (**required**): Text content representing the document structure.
  - `filename` (optional): Base filename (default `edited_document.pdf`).
- **Success Response**: Downloadable `edited_<filename>` PDF.
- **Error Codes**:
  - `400`: Missing content.
  - `500`: Generation failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/save-edited-pdf \
    -F 'content=PROVISIONAL APPOINTMENT FOR DRIVING SKILL TEST\n...' \
    --output edited_document.pdf
  ```

### `POST /api/upload-pdf`
- **Purpose**: Ingest a PDF for editing, returning extracted text, positional metadata, and rendered page previews when possible.
- **Request**: `multipart/form-data`
  - `file` (**required**): PDF to analyze.
- **Success Response** (`200` JSON):
  - `success`: `true`
  - `filename`: Original filename.
  - `page_count`: Number of pages.
  - `mode`: `"image"` when page images were generated, `"text"` otherwise.
  - `page_images`: Array of `{ "page_num": int, "image_data": "data:image/jpeg;base64,..." }` (present in image mode).
  - `text_blocks`: Array of text overlay metadata with coordinates (image mode).
  - `full_text`: Cleaned text content (text mode).
  - `pdf_id`: Identifier for subsequent editing calls.
  - `message`: Human-readable summary.
- **Error Codes**:
  - `400`: Missing file, empty filename, or non-PDF file.
  - `500`: Extraction failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/upload-pdf \
    -F "file=@/path/invoice.pdf"
  ```
- **Notes**:
  - Requires PyMuPDF (`fitz`) and pdf2image with Poppler binaries available. When Poppler is missing, the endpoint falls back to text-only mode.
  - Stores a copy of the PDF as `stored_<uuid>_<filename>` in the temporary upload directory for future overlay edits.

### `POST /api/save-exact-pdf`
- **Purpose**: Generate a visually faithful PDF from provided content, including placeholders and layout elements.
- **Request**: `application/x-www-form-urlencoded` or `multipart/form-data`
  - `content` (**required**)
  - `filename` (optional): Base filename (default `exact_document.pdf`).
- **Success Response**: Downloadable `edited_<filename>` PDF.
- **Error Codes**:
  - `400`: Missing content.
  - `500`: Creation failure.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/save-exact-pdf \
    -F 'content=...' \
    -F 'filename=my.pdf' \
    --output edited_my.pdf
  ```

### `POST /api/save-edited-pdf-overlay`
- **Purpose**: Apply text overlays to a previously uploaded PDF using stored positional metadata.
- **Request**: `application/x-www-form-urlencoded` or `multipart/form-data`
  - `pdf_id` (**required**): Identifier returned by `/api/upload-pdf`.
  - `filename` (optional): Desired base filename for the edited PDF (`edited_<filename>`).
  - `edits` (**required**): JSON array describing text changes. Each edit supports:
    - `type`: `"overlay_content"`, `"text_block"`, or `"text_overlay"`.
    - Position and styling fields vary by type (`page`, `x`, `y`, `left`, `top`, `fontSize`, `originalText`, etc.).
- **Success Response**: Downloadable `edited_<filename>` PDF.
- **Error Codes**:
  - `400`: Missing required fields.
  - `404`: Stored PDF not found (requires reupload).
  - `500`: Overlay processing error.
- **Example**:
  ```bash
  curl -X POST http://localhost:5000/api/save-edited-pdf-overlay \
    -F "pdf_id=<uuid-from-upload>" \
    -F "filename=final.pdf" \
    -F 'edits=[{"page":1,"type":"text_overlay","left":10,"top":20,"text":"Updated"}]' \
    --output edited_final.pdf
  ```
- **Notes**:
  - Keeps the stored original PDF on disk to support additional editing sessions.
  - Relies on PyMuPDF (`fitz`) for rectangle redaction and text insertion.

### `GET /api/health`
- **Purpose**: Health check endpoint to confirm the service is reachable.
- **Response**: JSON `{ "status": "ok" }`.

---

## Python Utility Functions (`converters.py`)

All converter utilities return a filesystem path to a generated artifact stored in the system temporary directory. Callers are responsible for moving or deleting the outputs when finished. Unless otherwise stated, functions raise generic `Exception` with explanatory text when operations fail.

### `convert_image_to_pdf(image_path)`
- **Description**: Converts common image formats to a single-page PDF while maintaining aspect ratio.
- **Parameters**: `image_path` (str) — path to the source image.
- **Returns**: Absolute path to the generated PDF.
- **Example**:
  ```python
  from converters import convert_image_to_pdf

  pdf_path = convert_image_to_pdf("/tmp/photo.jpg")
  print(f"PDF saved at {pdf_path}")
  ```

### `convert_word_to_pdf(word_path)`
- **Description**: Converts a Word document to PDF. On Windows, attempts to use `docx2pdf` with fallbacks to ReportLab rendering; on other platforms, uses a ReportLab-based text layout.
- **Parameters**: `word_path` (str) — input `.docx` or `.doc` file.
- **Returns**: Path to the generated PDF.

### `convert_pdf_to_images(pdf_path)`
- **Description**: Renders each page of a PDF to PNG images using `pdf2image`. Includes Poppler path fallbacks for Windows; returns a placeholder rendering when Poppler is unavailable.
- **Parameters**: `pdf_path` (str).
- **Returns**: List of file paths pointing to generated PNG images.
- **Raises**: `Exception` if conversion fails.

### `convert_pdf_to_word(pdf_path)`
- **Description**: Extracts text from each PDF page and writes it into a `.docx` file (basic formatting).
- **Parameters**: `pdf_path` (str).
- **Returns**: Path to the generated Word document.

### `convert_pdf_to_excel(pdf_path)`
- **Description**: Writes line-by-line text from the PDF into the first column of an Excel workbook.
- **Parameters**: `pdf_path` (str).
- **Returns**: Path to the generated Excel file.

### `convert_pdf_to_ppt(pdf_path)`
- **Description**: Converts PDF pages to slides by placing rendered images into a PowerPoint presentation.
- **Parameters**: `pdf_path` (str).
- **Returns**: Path to the generated PowerPoint file.

### `merge_pdfs(pdf_paths)`
- **Description**: Concatenates multiple PDFs into a single document using `PyPDF2.PdfMerger`.
- **Parameters**: `pdf_paths` (Iterable[str]) — ordered list of PDFs to merge.
- **Returns**: Path to the combined PDF.

### `compress_pdf(pdf_path, level='medium')`
- **Description**: Compresses PDF content streams via `PyPDF2`’s `compress_content_streams`.
- **Parameters**:
  - `pdf_path` (str)
  - `level` (str, optional): Currently informational.
- **Returns**: Path to the compressed PDF.

### `rearrange_pdf_pages(pdf_path, page_order)`
- **Description**: Rebuilds a PDF with pages arranged according to `page_order`.
- **Parameters**:
  - `pdf_path` (str)
  - `page_order` (Iterable[int]): Zero-based indices.
- **Returns**: Path to the rearranged PDF.

### `create_pdf_from_html(html_content)`
- **Description**: Converts HTML-like content into a styled PDF using ReportLab, including custom headings, spacing, and table detection.
- **Parameters**: `html_content` (str).
- **Returns**: Path to the created PDF.

### `get_pdf_page_count(pdf_path)`
- **Description**: Reads the number of pages in a PDF.
- **Parameters**: `pdf_path` (str).
- **Returns**: Integer page count.

### `extract_doc_content(doc_path)`
- **Description**: Extracts paragraph text from a Word document and returns HTML snippets.
- **Parameters**: `doc_path` (str).
- **Returns**: String containing `<p>` elements.

### `save_html_to_doc(html_content, filename)`
- **Description**: Parses HTML text and writes each text node into a Word document.
- **Parameters**:
  - `html_content` (str)
  - `filename` (str): Desired output filename.
- **Returns**: Path to the saved document.

### `create_enhanced_pdf_from_text(text_content, filename)`
- **Description**: Generates a PDF with precise positioning tailored to a specific driving test appointment template.
- **Parameters**:
  - `text_content` (str)
  - `filename` (str): Base filename for the enhanced PDF.
- **Returns**: Path to the generated PDF.

### `create_exact_format_pdf(text_content, filename)`
- **Description**: Produces a PDF that mimics the original document layout, including borders and placeholder graphics (e.g., QR code area).
- **Parameters**:
  - `text_content` (str)
  - `filename` (str)
- **Returns**: Path to the generated PDF.

### `create_pdf_with_image_preservation(text_content, filename, original_pdf_path=None)`
- **Description**: Similar to `create_exact_format_pdf` but aimed at preserving visual elements and optional overlays when `original_pdf_path` is available.
- **Parameters**:
  - `text_content` (str)
  - `filename` (str)
  - `original_pdf_path` (str, optional)
- **Returns**: Path to the generated PDF.

### `add_text_overlays_to_pdf(pdf_path, edits)`
- **Description**: Applies text overlays, redactions, and textbox insertions on specific pages using PyMuPDF.
- **Parameters**:
  - `pdf_path` (str): Source PDF.
  - `edits` (Iterable[dict]): Edit instructions matching the format outlined under `/api/save-edited-pdf-overlay`.
- **Returns**: Path to the edited PDF.

---

## Helper Functions in `app.py`

These helpers support the HTTP endpoints and may be reused if you expand the application.

### `allowed_file(filename, file_type)`
- **Description**: Validates that `filename` has an extension allowed for the given `file_type` (`image`, `word`, `pdf`, `excel`, `ppt`).
- **Returns**: `True`/`False`.

### `get_file_extension(filename)`
- **Description**: Extracts the lowercase extension from a filename (without the leading dot).
- **Returns**: Extension string or `''` if none.

### `clean_pdf_text(text)`
- **Description**: Normalizes extracted PDF text by trimming trailing whitespace while preserving line structure and blank lines.
- **Returns**: Cleaned string.

---

## Working with Temporary Files

- Uploads are saved to a temporary directory configured via `app.config['UPLOAD_FOLDER']` (created at startup using `tempfile.mkdtemp()`).
- Converter utilities also write outputs to the system temporary directory (`tempfile.gettempdir()`).
- HTTP responses register cleanup hooks that delete temporary inputs and outputs once the response completes. If you invoke the utility functions directly, delete the generated files yourself when finished.

---

## Error Handling Guidelines

- API endpoints return JSON bodies for errors (`{ "error": "<message>" }`) along with appropriate HTTP status codes (400, 404, 500, 501).
- Utility functions raise exceptions instead of returning sentinel values; wrap calls in `try/except` blocks to surface detailed error messages to users.

---

## Extending the System

- To add a new conversion type, implement a converter in `converters.py`, then extend the `POST /api/convert` handler with validation and response logic.
- For additional PDF editing features, consider enriching the edit instruction schema consumed by `add_text_overlays_to_pdf`.
- Ensure any newly generated files register cleanup callbacks (`response.call_on_close`) to avoid leaving temporary files on disk.

