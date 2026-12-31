# Research note

## 1. Chunking

| Option | How it works | Result |
| --- | --- | --- |
| By section heading | One chunk per `### n.n` | Keeps rules and tables together and gives the section number |
| Fixed 120 words, 30 overlap | Sliding window | Cuts across sections: right section first only 13/21 |

I chose section headings, because every answer must name a section.

## 2. Retrieval

21 covered questions, run with `python eval/compare_retrieval.py`.

| Option | Right section first | In top 5 |
| --- | --- | --- |
| BM25, by section, title boost | 21/21 | 21/21 |
| BM25, by section, no title boost | 21/21 | 21/21 |
| BM25, fixed chunks | 13/21 | 14/21 |
| TF-IDF cosine, by section | 20/21 | 21/21 |

I chose BM25 by section (top 5) with a small synonym list. It needs no downloads and is easy to explain.
The title boost made no difference on this set. Embeddings and hybrid search were not tested.

Reference: Robertson and Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond" (2009).

## 3. Stopping made-up answers

- Superseded policies (Appendix A) are never indexed.
- The model must return a section and a quote.
- The quote must be in the cited section, or match a row of its table.
- Numbers in the answer must appear in the retrieved sections or the question.
- Without a model, the assistant refuses when the best section matches too little of the question.

Limit: these checks do not prove that the quote answers the question.

## 4. Accuracy on my 26 questions

| Measure | No model | llama3.2, before fixes | llama3.2, after fixes |
| --- | --- | --- | --- |
| Right fact | 15/21 | 18/21 | 20/21 |
| Right section | 17/21 | 18/21 | 20/21 |
| Not covered: said "ask HR" | 5/5 | 5/5 | 5/5 |
| Covered, refused by mistake | 4/21 | 3/21 | 1/21 |

The two fixes: accept table-row quotes (hotel limit) and add synonyms for "refer" (referral bonus).
The remaining miss is a trick question, which the assistant refuses.

These scores are optimistic. I fixed the two misses after seeing them, and the questions were written
with AI help, not by real employees.

## 5. Next steps

Test on new unseen questions, then try hybrid search.