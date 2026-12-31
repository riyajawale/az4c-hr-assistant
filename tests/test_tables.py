"""Table quotes: accept the right row, reject another grade's row."""
from assistant.model_answer import table_row

TABLE = """| Grade | Hotel limit per night |
|---|---|
| G1 | ₹3,500 |
| G3 | ₹5,500 |"""
QUESTION = "What is the hotel limit for grade G3?"


def test_quote_from_the_right_row_is_accepted():
    assert table_row("Hotel limit per night | ₹5,500", QUESTION, TABLE)


def test_quote_from_another_grade_is_rejected():
    assert table_row("Hotel limit per night | ₹3,500", QUESTION, TABLE) is None