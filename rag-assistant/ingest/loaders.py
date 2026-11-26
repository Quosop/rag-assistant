"""Загрузчики документов. Каждый возвращает список (номер_страницы, текст).
Для форматов без страниц номер страницы = 0."""
import re
from pathlib import Path

SUPPORTED = {".txt", ".md", ".pdf", ".docx", ".html", ".htm"}


def _read_text(path: Path) -> str:
    for enc in ("utf-8", "utf-8-sig", "cp1251"):
        try:
            return path.read_text(encoding=enc)
        except UnicodeDecodeError:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")


def load_txt(path: Path):
    return [(0, _read_text(path))]


def load_pdf(path: Path):
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    return [(i, page.extract_text() or "") for i, page in enumerate(reader.pages, 1)]


def load_docx(path: Path):
    from docx import Document

    doc = Document(str(path))
    return [(0, "\n\n".join(p.text for p in doc.paragraphs if p.text.strip()))]


def load_html(path: Path):
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(_read_text(path), "html.parser")
    for tag in soup(["script", "style", "nav", "footer", "header"]):
        tag.decompose()
    lines = []
    for el in soup.find_all(["h1", "h2", "h3", "h4", "p", "li"]):
        t = el.get_text(" ", strip=True)
        if not t:
            continue
        if el.name.startswith("h"):
            t = "# " + t
        lines.append(t)
    return [(0, "\n\n".join(lines))]


LOADERS = {
    ".txt": load_txt,
    ".md": load_txt,
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".html": load_html,
    ".htm": load_html,
}


def load_document(path: Path):
    pages = LOADERS[path.suffix.lower()](path)
    # убираем лишние пробелы, но сохраняем абзацы
    return [(p, re.sub(r"[ \t]+", " ", t)) for p, t in pages]
