"""Compare ways of chunking and searching: how often is the right section found?"""
import json
import math
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assistant.handbook import Section, split_sections  # noqa: E402
from assistant.qa import load_handbook  # noqa: E402
from assistant.retrieval import BM25, expand, tokenize  # noqa: E402


def fixed_chunks(sections, size=120, overlap=30):
    """Cut the text every `size` words; each chunk is credited to the section most of its words come from."""
    words = [(w, s.number) for s in sections for w in f"{s.title} {s.body}".split()]
    chunks = []
    for start in range(0, len(words), size - overlap):
        part = words[start:start + size]
        owner = Counter(number for _, number in part).most_common(1)[0][0]
        chunks.append(Section(owner, "", "", " ".join(w for w, _ in part)))
    return chunks


class TfIdf(BM25):
    """Cosine similarity of TF-IDF vectors, using the same words as BM25."""

    def vector(self, counts):
        weights = {w: c * self.idf(w) for w, c in counts.items()}
        length = math.sqrt(sum(v * v for v in weights.values())) or 1.0
        return {w: v / length for w, v in weights.items()}

    def score(self, words, index):
        query, doc = self.vector(Counter(words)), self.vector(self.docs[index])
        return sum(v * doc.get(w, 0.0) for w, v in query.items())


def main() -> None:
    questions = json.loads((ROOT / "eval" / "questions.json").read_text(encoding="utf-8"))
    questions = [q for q in questions if q["section"]]
    sections = split_sections(load_handbook())
    options = {
        "BM25, by section heading": BM25(sections),
        "BM25, by section, no title boost": BM25(sections, title_weight=1),
        "BM25, fixed 120 words, 30 overlap": BM25(fixed_chunks(sections), title_weight=1),
        "TF-IDF cosine, by section": TfIdf(sections),
    }
    for name, index in options.items():
        ranked = [[s.number for s in index.search(q["q"])] for q in questions]
        top1 = sum(bool(r) and r[0] == q["section"] for r, q in zip(ranked, questions))
        top5 = sum(q["section"] in r for r, q in zip(ranked, questions))
        print(f"{name:36} top-1 {top1}/{len(questions)}   top-5 {top5}/{len(questions)}")


if __name__ == "__main__":
    main()
