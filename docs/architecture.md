# Architecture

React sends uploads and questions to FastAPI. The API stores original PDFs under generated IDs and metadata in SQLite. PyMuPDF validates and renders pages. Gemini receives the complete PDF and returns a structured answer. The backend checks page ranges and exact text excerpts before storing the answer. The source viewer requests a rendered page from the API.

The architecture uses whole-document input. There is no retrieval index. This keeps visual and cross-page context available for modest documents.
