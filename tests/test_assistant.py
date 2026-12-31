"""Own tests: they need no model."""
from assistant import model_answer
from assistant.handbook import split_sections

BOOK = """## 4. Kinds of leave
### 4.1 Casual leave
Every employee gets 8 days of casual leave in a leave year.
## Appendix A: Superseded policies
### A.1 Old casual leave (superseded by 4.1)
Every employee gets 12 days.
"""
SECTIONS = split_sections(BOOK)
QUOTE = "Every employee gets 8 days of casual leave"


def test_superseded_policies_are_not_indexed():
    assert [s.number for s in SECTIONS] == ["4.1"]


def test_supported_answer_is_accepted():
    data = {"section": "4.1", "quote": QUOTE, "answer": "You get 8 days."}
    assert model_answer.verified_section(data, "How many?", SECTIONS).number == "4.1"


def test_invented_number_is_rejected():
    data = {"section": "4.1", "quote": QUOTE, "answer": "You get 100 days."}
    assert model_answer.verified_section(data, "How many?", SECTIONS) is None


def test_invented_quote_is_rejected():
    data = {"section": "4.1", "quote": "Gym fees are paid by the company.", "answer": "Yes."}
    assert model_answer.verified_section(data, "Gym?", SECTIONS) is None


def test_model_saying_not_found_gives_no_answer(monkeypatch):
    monkeypatch.setattr(model_answer, "chat", lambda messages: '{"found": false}')
    assert model_answer.ask_model("Gym?", SECTIONS) is None
