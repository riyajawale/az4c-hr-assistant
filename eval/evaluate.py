"""Score the assistant on eval/questions.json.

    python eval/evaluate.py --me your.email@example.com
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "data")]

from assistant import answer  # noqa: E402
from assistant.model_answer import plain  # noqa: E402
from generate import values  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--me", required=True, help="the email used to make data/handbook.md")
    known = values(parser.parse_args().me)
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    covered = [q for q in questions if q["section"]]
    facts = sections = refused = wrong_refusals = 0
    for item in questions:
        got = answer(item["q"])
        number = (got["section"] or "").split(" ")[0] or None
        if item["section"] is None:
            refused += number is None
            ok = number is None
        else:
            has_facts = all(plain(f.format(**known)) in plain(got["answer"]) for f in item["facts"])
            sections += number == item["section"]
            facts += has_facts
            wrong_refusals += number is None
            ok = number == item["section"] and has_facts
        if not ok:
            print(f"MISS: {item['q']}\n      -> {got['section']} | {got['answer'][:110]}")
    missing = len(questions) - len(covered)
    print(f"\nQuestions: {len(questions)}\nRight fact: {facts}/{len(covered)}\nRight section: {sections}/{len(covered)}")
    print(f"Not covered, refused: {refused}/{missing}\nCovered, refused by mistake: {wrong_refusals}/{len(covered)}")


if __name__ == "__main__":
    main()
