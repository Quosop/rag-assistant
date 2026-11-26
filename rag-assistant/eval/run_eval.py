"""Прогон тестовых вопросов -> eval/results.csv для ручной оценки релевантности.

    python -m eval.run_eval

Откройте results.csv в Excel, поставьте 1/0 в колонке «релевантно»
и посчитайте долю. Это и есть метрика для критерия оценки №2.
"""
import csv
from pathlib import Path

from rag.pipeline import answer

HERE = Path(__file__).parent


def main():
    questions = [q.strip() for q in (HERE / "questions.txt").read_text(encoding="utf-8").splitlines() if q.strip()]
    out = HERE / "results.csv"
    with out.open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["вопрос", "ответ", "источники", "релевантно (1/0)", "комментарий"])
        for i, q in enumerate(questions, 1):
            print(f"[{i}/{len(questions)}] {q}")
            try:
                r = answer(q)
                w.writerow([q, r["answer"], "\n".join(r["sources"]), "", ""])
            except Exception as e:
                w.writerow([q, f"ОШИБКА: {e}", "", "", ""])
    print(f"\nГотово: {out}")


if __name__ == "__main__":
    main()
