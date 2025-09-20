import io, requests
from typing import Tuple
from pypdf import PdfReader
import trafilatura

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"}

def is_pdf_url(url: str) -> bool:
    return url.lower().endswith(".pdf") or "/pdf" in url.lower()

def fetch_and_extract(url: str) -> Tuple[str, str]:
    """Return (text, error). On success: text!= '', error==''."""
    try:
        r = requests.get(url, headers=HEADERS, timeout=40, stream=True)
        r.raise_for_status()
        content_type = (r.headers.get("Content-Type") or "").lower()
        if "application/pdf" in content_type or is_pdf_url(url):
            buf = io.BytesIO(r.content)
            reader = PdfReader(buf)
            texts = []
            for page in reader.pages[:10]:  # limit for speed
                texts.append(page.extract_text() or "")
            text = "\n".join(texts).strip()
            if not text:
                return "", "PDF extraction returned empty text."
            return text, ""
        else:
            extracted = trafilatura.extract(r.content, include_comments=False, include_tables=False)
            if not extracted:
                return "", "HTML extractor failed."
            return extracted.strip(), ""
    except Exception as e:
        return "", f"Fetch/extract failed: {e}"
