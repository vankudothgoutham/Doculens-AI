"""Prepare supplemental images and optional OCR for pages with little native text."""
from functools import lru_cache
from pathlib import Path
import shutil
import subprocess

import pymupdf
from google.genai import types

MIN_TEXT = 30
MAX_SUPPLEMENTS = 8

def needs_supplement(page):
    if len(page.get_text().strip()) < MIN_TEXT:
        return True
    # A scanned page can still have a selectable header or page number.
    area = page.rect.get_area()
    return bool(area and any((pymupdf.Rect(image["bbox"]) & page.rect).get_area() / area >= .55
                             for image in page.get_image_info()))

@lru_cache(maxsize=8)
def page_supplements(path: str, modified_ns: int):
    supplements = []
    with pymupdf.open(path) as pdf:
        for index, page in enumerate(pdf):
            if not needs_supplement(page):
                continue
            if len(supplements) >= MAX_SUPPLEMENTS:
                break
            scale = min(2.0, 2000 / max(page.rect.width, page.rect.height))
            image = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), alpha=False).tobytes("png")
            text = recognize(image)
            supplements.append((index + 1, image, text))
    return tuple(supplements)

def recognize(image: bytes) -> str:
    executable = shutil.which("tesseract")
    if not executable:
        return ""
    try:
        result = subprocess.run(
            [executable, "stdin", "stdout", "--psm", "3"], input=image,
            capture_output=True, timeout=20, check=False
        )
        return result.stdout.decode("utf-8", errors="replace").strip() if result.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""

def supplements_for(path: Path):
    return page_supplements(str(path), path.stat().st_mtime_ns)

def document_parts(path: Path):
    parts = [types.Part.from_bytes(data=path.read_bytes(), mime_type="application/pdf")]
    for page, image, text in supplements_for(path):
        parts.append(f"Supplemental image of physical PDF page {page}.")
        parts.append(types.Part.from_bytes(data=image, mime_type="image/png"))
        if text:
            parts.append(f"OCR transcription of physical page {page}, possibly imperfect:\n{text[:12000]}")
    return parts

def extracted_text(page, supplements):
    native = page.get_text()
    ocr = next((text for number, _, text in supplements if number == page.number + 1), "")
    return native + "\n" + ocr
