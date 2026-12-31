"""Ask one question from the terminal: python ask.py "How many sick leaves do I get?" """
import sys

from assistant import answer

result = answer(" ".join(sys.argv[1:]))
print(result["answer"])
print("Section:", result["section"] or "none")
