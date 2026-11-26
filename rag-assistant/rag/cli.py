"""Минимальный уровень: запрос -> поиск -> ответ в консоли.

    python -m rag.cli "Какие этапы у Scrum?"
    python -m rag.cli            # интерактивный режим
"""
import sys

from .pipeline import answer


def _print(res: dict):
    print("\n" + res["answer"])
    if res["sources"]:
        print("\nИсточники:")
        for s in res["sources"]:
            print("  " + s)
    print()


def main():
    if len(sys.argv) > 1:
        _print(answer(" ".join(sys.argv[1:])))
        return
    print("Введите вопрос (пустая строка — выход)")
    while True:
        q = input("> ").strip()
        if not q:
            break
        _print(answer(q))


if __name__ == "__main__":
    main()
