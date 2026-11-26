from .config import HISTORY_MESSAGES, TOP_K
from .llm import ask
from .store import search

SYSTEM_PROMPT = """Ты — ИИ-ассистент для студентов по проектной деятельности: \
Agile, Scrum, Kanban, DevOps, ТЗ, ГОСТы, планирование задач, роли в команде.

Правила:
1. Отвечай ТОЛЬКО на основе фрагментов из базы знаний, которые даны ниже.
2. Если в них нет ответа, прямо скажи: «В моей базе знаний нет информации по этому вопросу» \
и предложи переформулировать вопрос. Ничего не выдумывай.
3. Отвечай по-русски, кратко и по делу, структурируй ответ (списки, шаги).
4. Ссылайся на источники номерами в квадратных скобках, например [1], [2]."""


def _format_context(hits: list[dict]) -> str:
    parts = []
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        where = m["source"]
        if m.get("page"):
            where += f", стр. {m['page']}"
        if m.get("section"):
            where += f", «{m['section']}»"
        parts.append(f"[{i}] ({where})\n{h['text']}")
    return "\n\n".join(parts)


def _format_sources(hits: list[dict]) -> list[str]:
    out, seen = [], set()
    for i, h in enumerate(hits, 1):
        m = h["meta"]
        key = (m["source"], m.get("page"), m.get("section"))
        if key in seen:
            continue
        seen.add(key)
        line = f"[{i}] {m['source']}"
        if m.get("page"):
            line += f", стр. {m['page']}"
        if m.get("section"):
            line += f" — {m['section']}"
        out.append(line)
    return out


def answer(question: str, history: list[dict] | None = None, k: int = TOP_K) -> dict:
    """history: [{"role": "user"|"assistant", "content": "..."}] — предыдущие реплики."""
    hits = search(question, k)
    if not hits:
        return {
            "answer": "В моей базе знаний нет информации по этому вопросу. "
            "Попробуйте переформулировать вопрос.",
            "sources": [],
            "hits": [],
        }
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages += (history or [])[-HISTORY_MESSAGES:]
    messages.append(
        {
            "role": "user",
            "content": f"Фрагменты из базы знаний:\n\n{_format_context(hits)}"
            f"\n\nВопрос студента: {question}",
        }
    )
    text = ask(messages)
    return {"answer": text, "sources": _format_sources(hits), "hits": hits}
