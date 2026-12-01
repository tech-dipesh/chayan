import logging
import re

from pypdf import PdfReader

from src.config import doc, first_page, last_page, pdf_path

logging.getLogger("pypdf").setLevel(logging.ERROR)

def read_annual(reader): return [{"page": n, "text": reader.pages[n - 1].extract_text() or ""} for n in range(first_page, last_page + 1)]

def read_interim(reader):
    out = []
    for n, p in enumerate(reader.pages, 1):
        text = p.extract_text() or ""
        if "CONTENTS" in text: continue
        if out and re.search(r"Report on Review of Interim", text): break
        if out or re.search(r"Chairman.s Statement", text): out.append({"page": n, "text": text})
    return out

def read_pages():
    reader = PdfReader(pdf_path)
    return read_annual(reader) if doc == "annual" else read_interim(reader)
