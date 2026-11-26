"""Чанкинг: режем по абзацам и заголовкам, а не по фиксированной длине.
Заголовки (Markdown, пункты ГОСТов вида «1.2 Название», ЗАГЛАВНЫЕ СТРОКИ)
начинают новый чанк, раздел сохраняется в метаданных."""
import re

HEADING_RE = re.compile(
    r"^(#{1,6}\s+.+"
    r"|\d+(\.\d+)*\.?\s+[А-ЯЁA-Z].{0,100}"
    r"|[А-ЯЁA-Z][А-ЯЁA-Z\s\-]{5,80})$"
)


def _hard_split(text: str, max_chars: int) -> list[str]:
    if len(text) <= max_chars:
        return [text]
    sentences = re.split(r"(?<=[.!?])\s+", text)
    out, buf = [], ""
    for s in sentences:
        while len(s) > max_chars:  # совсем длинное «предложение»
            if buf:
                out.append(buf)
                buf = ""
            out.append(s[:max_chars])
            s = s[max_chars:]
        if len(buf) + len(s) + 1 > max_chars and buf:
            out.append(buf)
            buf = s
        else:
            buf = f"{buf} {s}".strip()
    if buf:
        out.append(buf)
    return out


def _tail(text: str, overlap: int) -> str:
    if overlap <= 0 or len(text) <= overlap:
        return ""
    tail = text[-overlap:]
    i = tail.find(" ")
    return tail[i + 1 :] if i != -1 else tail


def chunk_pages(pages, max_chars: int = 1800, overlap: int = 200) -> list[dict]:
    """pages: [(page_no, text)] -> [{"text", "page", "section"}]"""
    chunks: list[dict] = []
    buf, buf_page, buf_section, section = "", 0, "", ""

    def flush(keep_overlap: bool):
        nonlocal buf, buf_page, buf_section
        if buf.strip():
            chunks.append({"text": buf.strip(), "page": buf_page, "section": buf_section})
        buf = _tail(buf, overlap) if keep_overlap else ""

    for page, text in pages:
        for para in re.split(r"\n\s*\n", text):
            para = para.strip()
            if not para:
                continue
            first = para.splitlines()[0].strip()
            is_heading = (
                len(first) <= 100
                and not first.endswith((".", ",", ";", ":"))  # пункты списков и предложения — не заголовки
                and HEADING_RE.match(first)
            )
            if is_heading:
                flush(keep_overlap=False)  # новый раздел -> новый чанк
                section = first.lstrip("# ").strip()
            for piece in _hard_split(para, max_chars):
                if buf and len(buf) + len(piece) + 2 > max_chars:
                    flush(keep_overlap=True)
                if not buf.strip():
                    buf_page, buf_section = page, section
                buf = f"{buf}\n\n{piece}" if buf else piece
    flush(keep_overlap=False)
    return chunks
