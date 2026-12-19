# Validation summary

- Five fictional files processed: three text PDFs, a scanned PDF and an image.
- Extracted all five expected document numbers; verified test amounts.
- 13 of 25 default cells extracted from native text, 10 OCR values flagged for review, one missing customer and one conflicting total left blank.
- Automated tests passed: extraction modes, exception flags, workbook values and highlighting, spreadsheet formula injection protection, invalid file handling.
- Local HTTP integration test passed: interface served, demo endpoint, multi-file upload endpoint, manual correction payload, Excel download. JavaScript syntax checked.
- Full rendered browser UI interaction could not be validated in this environment because the installed Chromium executable was missing its browser binary. The portfolio graphic depicts actual test output, not a browser screenshot.
