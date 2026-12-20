# Limitations

Live accuracy with the replacement model has not been measured. The model may misread charts, diagrams and scans. Page validation cannot prove visual evidence is correct. Arithmetic is supplied by the model. Large PDFs may exceed provider request or context limits even when accepted locally. Token cost estimates depend on configured rates and are not billed amounts. Local SQLite storage is intended for a single user.


## Revised pipeline

Optional Tesseract OCR is used only on pages with little native text. The current Windows environment has no Tesseract executable. Visual fallback receives rendered pages, but the revised scan answer has not been verified with Gemini. Supplemental images are limited to eight pages. Image rotation inside a page and low resolution can still impair recognition. Numeric inputs come from the model and require review. Cached answers are process-local and do not survive a restart.
