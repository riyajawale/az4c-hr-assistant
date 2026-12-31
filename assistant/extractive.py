"""Fallback when no model is reachable: quote the best sentence of the best section."""
from __future__ import annotations

import re

from .handbook import Section
from .retrieval import BM25, expand, tokenize

MIN_COVERAGE = 0.45


def units(body: str) -> list[str]:
    """Sentences, plus table rows rewritten as 'Header: value; ...'."""
    found: list[str] = []
    header: list[str] = []
    for line in body.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if set(line) <= set("|-: "):
                continue
            if not header:
                header = cells
            else:
                found.append("; ".join(f"{h}: {c}" for h, c in zip(header, cells)))
        else:
            header = []
            found.extend(s for s in re.split(r"(?<=[.!?])\s+", line.strip()) if s)
    return found


def coverage(index: BM25, question: str, section: Section) -> float:
    """Share of the question's words (rare words count more) that appear in the section."""
    words = set(tokenize(question))
    present = set(tokenize(expand(f"{section.title} {section.chapter} {section.body}")))
    expanded = {w for w in words if w in present or set(tokenize(expand(w))) & present}
    total = sum(index.idf(w) for w in words)
    return sum(index.idf(w) for w in expanded) / total if total else 0.0


def extract(index: BM25, question: str, sections: list[Section]) -> tuple[str, Section] | None:
    if not sections or coverage(index, question, sections[0]) < MIN_COVERAGE:
        return None
    best = sections[0]
    words = set(tokenize(expand(question)))
    wants_number = re.search(r"how (many|much|long)|limit|amount|period|allowance", question.lower())

    def score(unit: str) -> float:
        overlap = sum(index.idf(w) for w in words & set(tokenize(unit)))
        return overlap + (2.0 if wants_number and re.search(r"\d", unit) else 0.0)

    candidates = units(best.body)
    return (max(candidates, key=score)[:790], best) if candidates else None
