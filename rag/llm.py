import threading

from .config import (
    GIGACHAT_CA_BUNDLE,
    GIGACHAT_CREDENTIALS,
    GIGACHAT_MODEL,
    GIGACHAT_SCOPE,
    GIGACHAT_VERIFY_SSL,
)

_client = None
_lock = threading.Lock()


def _get_client():
    global _client
    if _client is None:
        from gigachat import GigaChat

        if not GIGACHAT_CREDENTIALS:
            raise RuntimeError("Не задан GIGACHAT_CREDENTIALS в .env")
        kwargs = dict(
            credentials=GIGACHAT_CREDENTIALS,
            scope=GIGACHAT_SCOPE,
            model=GIGACHAT_MODEL,
            verify_ssl_certs=GIGACHAT_VERIFY_SSL,
        )
        if GIGACHAT_CA_BUNDLE:
            kwargs["ca_bundle_file"] = GIGACHAT_CA_BUNDLE
        _client = GigaChat(**kwargs)
    return _client


def ask(messages: list[dict], temperature: float = 0.2, max_tokens: int = 900) -> str:
    """messages: [{"role": "system"|"user"|"assistant", "content": "..."}]"""
    from gigachat.models import Chat, Messages, MessagesRole

    roles = {
        "system": MessagesRole.SYSTEM,
        "user": MessagesRole.USER,
        "assistant": MessagesRole.ASSISTANT,
    }
    chat = Chat(
        messages=[Messages(role=roles[m["role"]], content=m["content"]) for m in messages],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    # GigaChat в бесплатном режиме работает в один поток, поэтому лок.
    with _lock:
        resp = _get_client().chat(chat)
    return resp.choices[0].message.content.strip()
