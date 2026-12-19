# DocLedger — PDF-to-Excel extraction demonstration

Original, local prototype built with AI-assisted development. A fictional-data demonstration for a freelance portfolio, not evidence of a previous client engagement or a production deployment.

## Quick start
Install Python 3.10+ and Tesseract OCR with English language data (ensure `tesseract --version` works from a terminal). For Windows, install Tesseract separately and add it to PATH. Then:

```
python -m pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:8765 in your browser. Click **Load sample documents** to run the five included fictional documents, or upload your own PDFs/images. Windows users can use Start-Windows.bat after installing Python and Tesseract. If the browser opens before startup, refresh.

## Workflow
1. Batch upload mixed text-based PDFs, scanned PDFs and images; per-page text parsing or OCR fallback.
2. Select common output fields or label-derived suggestions, and add custom fields.
3. Review highlighted OCR-derived, missing, invalid or conflicting values. View source text and confirm or correct the field; conflicts and missing values stay blank.
4. Export an Excel workbook with one row per file and a review log sheet; comments and highlighting preserve uncertainty.

## Scope and limitations
- 10 files per batch, 12 MB per file, 45 MB total from browser; up to 20 PDF pages per file.
- English OCR; label/value parsing, not a general-purpose AI model. Handwritten, irregular tables or unlabeled fields may need manual review. OCR output is always flagged for verification. Text matching is not a guarantee of accuracy.
- This is a single-user localhost prototype. No external AI API, no database, no login, no production deployment, and no guaranteed data retention or OCR accuracy. Do not expose it to the internet as-is or use sensitive documents without appropriate approval.
- Excel output uses strings to preserve identifiers/precision; values can be manually converted where needed. No automatic tax or accounting treatment.
- Test locally against actual client samples, requirements and acceptance criteria before committing to production work.

## Portfolio description
DocLedger is a document-processing proof of concept for batch conversion of PDFs and scanned images into structured Excel data. It combines native PDF parsing, Tesseract OCR, automatic label-based field suggestions, manual review and an audit log. It was built and tested using fictional invoices and receipts. It demonstrates finance-oriented data validation and AI-assisted software development, rather than claiming prior paid OCR contracts.
