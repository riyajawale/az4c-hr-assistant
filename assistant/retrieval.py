"""Keyword search (BM25) over handbook sections."""
from __future__ import annotations

import math
import re
from collections import Counter

from .handbook import Section

STOPWORDS = frozenset(
    "a an and are as at be been by can could do does for from get gets got has have how i if in is it its "
    "many may me much my of on or our per should so that the their them there they this to up us was we what "
    "when where which who will with would you your am company employee employees take want need please tell "
    "about any after before need s t long often going yearly quota".split()
)
# Words employees use -> words the handbook uses.
SYNONYMS = {
    "referring": "referral refer", "refer": "referral",
    "wfh": "work home hybrid", "remote": "work home remotely", "cl": "casual leave", "el": "earned leave",
    "sl": "sick leave", "lwp": "leave without pay", "resign": "notice period leaving", "quit": "notice period leaving",
    "resignation": "notice period leaving", "ram": "memory laptop", "phone": "mobile", "doctor": "medical certificate",
    "vacation": "earned leave", "salary": "pay", "reimburse": "claim", "reimbursement": "claim",
    "wedding": "marriage", "dad": "paternity", "father": "paternity", "mother": "maternity",
    "baby": "maternity paternity", "died": "bereavement death", "passed": "bereavement death",
}


def stem(word: str) -> str:
    """Very light stemming so that 'leaves' matches 'leave' and 'claiming' matches 'claim'."""
    for suffix in ("ing", "ies", "es", "ed", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            word = word[: -len(suffix)] + ("y" if suffix == "ies" else "")
            break
    return word[:-1] if word.endswith("e") and len(word) > 3 else word


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [stem(w) for w in words if w not in STOPWORDS]


def expand(question: str) -> str:
    extra = [SYNONYMS[w] for w in re.findall(r"[a-z]+", question.lower()) if w in SYNONYMS]
    return " ".join([question, *extra])


class BM25:
    def __init__(self, sections: list[Section], k1: float = 1.5, b: float = 0.75, title_weight: int = 3):
        self.sections, self.k1, self.b = sections, k1, b
        self.docs = [
            Counter(tokenize(f"{(s.title + ' ') * title_weight}{s.chapter} {s.body}")) for s in sections
        ]
        self.lengths = [sum(d.values()) for d in self.docs]
        self.average = sum(self.lengths) / max(len(self.lengths), 1)
        self.frequency = Counter(word for doc in self.docs for word in doc)

    def idf(self, word: str) -> float:
        seen = self.frequency.get(word, 0)
        return math.log(1 + (len(self.docs) - seen + 0.5) / (seen + 0.5))

    def score(self, words: list[str], index: int) -> float:
        doc = self.docs[index]
        norm = self.k1 * (1 - self.b + self.b * self.lengths[index] / self.average)
        return sum(self.idf(w) * doc[w] * (self.k1 + 1) / (doc[w] + norm) for w in words if doc[w])

    def search(self, question: str, top: int = 5) -> list[Section]:
        words = tokenize(expand(question))
        scored = sorted(((self.score(words, i), i) for i in range(len(self.docs))), reverse=True)
        return [self.sections[i] for score, i in scored[:top] if score > 0]