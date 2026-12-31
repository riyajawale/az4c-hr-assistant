"""Split the handbook into numbered sections."""
from __future__ import annotations

import re
from dataclasses import dataclass

HEADING = re.compile(r"^###\s+(\d+\.\d+|B\.\d+)\s+(.+?)\s*$")


@dataclass(frozen=True)
class Section:
    number: str
    title: str
    chapter: str
    body: str

    @property
    def label(self) -> str:
        return f"{self.number} {self.title}"


def split_sections(text: str) -> list[Section]:
    """One Section per '### n.n Title' heading.

    Superseded policies (A.n) never match HEADING, so they can never be retrieved.
    """
    sections: list[Section] = []
    chapter, current, lines = "", None, []

    def close() -> None:
        if current:
            sections.append(Section(current[0], current[1], chapter, "\n".join(lines).strip()))

    for line in text.splitlines():
        if line.startswith("## "):
            close()
            current, chapter = None, re.sub(r"^##\s+(\d+\.\s*)?", "", line).strip()
        elif line.startswith("### "):
            close()
            found = HEADING.match(line)
            current, lines = (found.groups() if found else None), []
        elif current:
            lines.append(line)
    close()
    return sections
