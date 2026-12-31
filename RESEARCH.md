# Research note

## 1. Chunking

| Option | How it works | Good for | Problem I found |
| --- | --- | --- | --- |
| By section heading | One chunk per `### n.n` | Keeps rules, exceptions and tables together; gives the section number | A long section dilutes single facts |
| Fixed 120 words, 30 overlap | Sliding window | Even chunk sizes | Cuts across sections: right section first only 12/21 |

**I chose:** by section heading, because answers must name a section.

## 2. Retrieval (21 covered questions, `python eval/compare_retrieval.py`)

| Option | Right section first | In top 5 |
| --- | --- | --- |
| BM25, by section, title boost | 20/21 | 21/21 |
| BM25, by section, no title boost | 20/21 | 21/21 |
| BM25, fixed chunks | 12/21 | 14/21 |
| TF-IDF cosine, by section | 19/21 | 21/21 |

**I chose:** BM25 by section, top 5, with a small synonym list (WFH, EL, dad...). It needs no downloads and I can explain
each score. The title boost made no difference on this set. BM25 and TF-IDF differ by only one question.

**Not tested:** embeddings and hybrid search. They could help with wording that my synonym list misses.

Reference: Robertson and Zaragoza, "The Probabilistic Relevance Framework: BM25 and Beyond" (2009).

## 3. Stopping made-up answers

- Appendix A (superseded policies) is never indexed.
- The model must reply in JSON with `found`, a section and an exact quote.
- The answer is rejected unless the cited section was retrieved, the quote is really in it, and every number appears
  in the retrieved sections or the question.
- The question is marked as untrusted in the prompt.
- Without a model: refuse when the best section covers under 45% of the question's weighted words.

Limits: a number from the question or another retrieved section passes the number check, so it can still be misused.
A correct calculated number (for example 70 - 60) is rejected.

## 4. My test set and accuracy

`eval/questions.json`, 26 questions. **These results are for the no-model fallback only.**

| Measure | Result |
| --- | --- |
| Right fact | 15/21 |
| Right section | 17/21 |
| Not covered: said "ask HR" | 5/5 |
| Covered, but said "ask HR" by mistake | 4/21 |

The misses are different wording (father passed away, referring a friend, resign on probation), two-part questions
(only one sentence is returned) and the trick question (refused). I set the 45% threshold and some stopwords using
these same questions, so the scores are optimistic. A second email's handbook gave the same totals, but it only
changes the numbers, not the wording.

**With a model:** not measured yet.

**What I would try next:** measure with a model, add new unseen questions, then try hybrid search.
