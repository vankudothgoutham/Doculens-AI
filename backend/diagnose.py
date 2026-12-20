"""Read-only Gemini configuration and model metadata check. No generation."""
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import errors

ROOT=Path(__file__).resolve().parents[1]

def main():
    load_dotenv(ROOT/".env")
    key=os.getenv("GEMINI_API_KEY","").strip()
    model=os.getenv("GEMINI_MODEL","gemini-3.5-flash-lite").strip()
    print("Environment file:", "present" if (ROOT/".env").exists() else "missing")
    print("API key configured:",bool(key))
    print("Selected model:",model)
    if not key:
        print("Add GEMINI_API_KEY to the project .env file.")
        return 1
    try:
        client=genai.Client(api_key=key,http_options={"timeout":15000})
        info=client.models.get(model=model)
        print("Model metadata:",info.name)
        print("generateContent supported:","generateContent" in (info.supported_actions or []))
        print("Generation and PDF answering remain unverified until a generation request succeeds.")
        return 0
    except errors.APIError as exc:
        print("Gemini metadata check failed, HTTP",exc.code)
        print("Check model access, credentials and project permissions.")
    except Exception as exc:
        print("Connection check failed:",type(exc).__name__)
        print("Check internet access and the backend environment.")
    return 1

if __name__=="__main__":
    raise SystemExit(main())
