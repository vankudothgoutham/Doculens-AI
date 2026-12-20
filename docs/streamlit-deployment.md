# Streamlit Community Cloud deployment

The entry point is streamlit_app.py. It calls the existing Python document engine directly, so Cloud does not need a separate FastAPI server. The React workspace remains available for local development.

## Publish

1. Create a GitHub repository containing the contents of this project folder. Include backend, streamlit_app.py, requirements.txt, and the documentation and evaluation files. Exclude .env, .streamlit/secrets.toml, uploads, data.db, node_modules, virtual environments and logs.
2. Sign in at https://share.streamlit.io/ with GitHub.
3. Select Create app and choose the repository, branch and streamlit_app.py as the entry point.
4. In Advanced settings, enter the following with your own key in place of the placeholder.

```toml
GEMINI_API_KEY = "your-key"
GEMINI_MODEL = "gemini-3.5-flash-lite"
```

5. Deploy and open the HTTPS URL shown by Streamlit.
6. Upload the synthetic test PDF and ask a question. Gemini usage depends on your Google project quota and billing tier.

Cloud storage is temporary. Uploaded PDFs and conversations can disappear after a restart. Use non-confidential documents in a shared app. Do not put your key in the GitHub repository.
