# DocuLens AI development instructions

## Workspace

- Work in this project directory. Preserve the existing application, data and UI unless the user requests a change.
- Inspect relevant code and Git status before editing. Preserve unrelated uncommitted work.
- Keep credentials, local databases, uploaded documents and generated dependencies out of commits. Use `.env.example` for placeholders.

## Development workflow

1. Understand the request and inspect the relevant files.
2. Implement changes in the existing project with clear module boundaries and a responsive interface.
3. Check dependencies and syntax, run relevant automated tests and the frontend build when appropriate, and fix regressions.
4. Report actual results and any limitations. Never claim live Gemini verification without a successful authorized request. Ask before making additional potentially billable requests.

## Git workflow

- Inspect status, branch and remotes before committing. Use the existing configured repository and preserve its history.
- Stage only relevant, reviewed changes after successful implementation and testing. Use a descriptive commit message.
- Push to the configured upstream when authorized. Never force push or overwrite existing work. If the remote or upstream is missing, report the blocker and request the existing repository URL or required access.
- Report commit and push status accurately. Never create a new hosted repository without an explicit request.

## Running the project

- Use Python 3.12 in `.venv` and Node.js with npm. Install Python dependencies from `requirements.txt` and frontend dependencies with `npm ci` in `frontend/web`.
- Use the VS Code tasks for the API and frontend. The development UI uses port 5173 and the API uses port 8001.
- Keep local configuration in `.env`; use `.env.example` as the template. Document setup and deployment changes in the README.
