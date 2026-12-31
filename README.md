
# AZ4C Campus Challenge – Level 4
## HR Policy Assistant

An AI-assisted HR policy question-answering system built for the AZ4C Campus Challenge.

The assistant answers employee questions using a generated company handbook. It retrieves relevant handbook sections, provides a short answer with its source section, and refuses to answer when the handbook does not support a response.

## Problem Statement

Employees frequently ask HR questions about leave, travel, reimbursements, working policies and other company rules.

The objective is to build an assistant that:

- Answers questions using only the employee handbook.
- Identifies the handbook section supporting the answer.
- Avoids inventing information.
- Responds with "Please ask HR" when the handbook does not cover a question.

## Features

- Section-based handbook processing.
- BM25 keyword retrieval.
- Synonym support for differently worded questions.
- Retrieval of the five most relevant sections.
- Optional local language model integration through Ollama.
- JSON-based model responses.
- Evidence verification using handbook quotes and numerical checks.
- Fallback answering when a language model is unavailable.
- Refusal handling for unsupported questions.

## Technology Stack

- Python 3
- BM25 information retrieval
- Ollama
- Llama 3.2
- Pytest
- Regular expressions and JSON

## Project Structure

```text
az4c-hr-assistant/
│
├── assistant/
│   ├── extractive.py
│   ├── handbook.py
│   ├── llm.py
│   ├── model_answer.py
│   ├── qa.py
│   └── retrieval.py
│
├── data/
│   ├── generate.py
│   ├── handbook.md
│   └── sample_qa.json
│
├── eval/
│   ├── compare_retrieval.py
│   ├── evaluate.py
│   └── questions.json
│
├── tests/
│   ├── test_assistant.py
│   └── test_sample.py
│
├── ask.py
├── conftest.py
├── requirements.txt
├── README.md
└── RESEARCH.md
```

## Setup and Installation

Requirements:

- Python 3.10 or newer
- Git
- Ollama (optional, for local model-based answering)

Install dependencies:

```bash
pip install -r requirements.txt
```

Generate your personal handbook using the email address from your AZ4C invitation:

```bash
python data/generate.py --me YOUR_INVITATION_EMAIL
```

## Running the Assistant

Ask a question:

```bash
python ask.py "How many casual leaves do I get?"
```

Example of a supported response:

```text
Answer: [Answer based on the handbook]
Section: [Relevant handbook section]
```

Example of an unsupported question:

```text
The handbook does not cover this. Please ask HR.
Section: none
```

## Optional Local Language Model

The project supports Ollama for local model-based answering.

Install Ollama and download the model:

```bash
ollama pull llama3.2
```

The assistant can use the local model through the Ollama-compatible API.

Model configuration is handled through the environment settings supported by `assistant/llm.py`. API keys and private credentials should never be committed.

## How the System Works

1. **Handbook loading:** The generated handbook is loaded and divided into numbered sections.
2. **Retrieval:** BM25 ranks sections according to their relevance to the employee's question.
3. **Context selection:** The five highest-ranked sections are provided as context.
4. **Answer generation:** The optional language model generates an answer using the retrieved handbook content.
5. **Verification:** The system checks the cited section, supporting quote and numerical information.
6. **Fallback:** When model-based answering is unavailable, the extractive fallback is used.
7. **Refusal:** Unsupported questions receive a response asking the employee to contact HR.

## Testing

Run the automated tests:

```bash
python -m pytest
```

Latest test result:

```text
13 passed
```

The test suite covers assistant behaviour and the provided sample questions.

## Evaluation

The retrieval and fallback evaluation is documented in `RESEARCH.md`.

Key retrieval results:

- BM25 with section-based chunks and title boost: 20/21 correct sections ranked first.
- BM25 with section-based chunks and title boost: 21/21 correct sections in the top five.
- Fixed-size chunks performed less effectively on this test set.

Fallback evaluation on the 26-question evaluation set:

- Right fact: 15/21 covered questions.
- Right section: 17/21 covered questions.
- Correct refusal on unsupported questions: 5/5.
- Covered questions incorrectly refused: 4/21.

These fallback results are not model-based accuracy results. Formal model evaluation remains future work.

## Challenges

- Retrieving the correct section when questions use different wording.
- Handling tables containing multiple numerical values.
- Preventing unsupported answers.
- Distinguishing daily allowances from hotel limits.
- Balancing accurate answers with safe refusal behaviour.

## Future Improvements

- Evaluate model-based answering on a larger unseen question set.
- Explore hybrid retrieval using BM25 and embeddings.
- Improve handling of questions with multiple parts.
- Improve evidence verification for table-based answers.
- Test on more independently written questions.

## AI Usage and Development

AI tools were used during development, including Claude and ChatGPT.

They assisted with initial code generation, debugging, test development and explanations of implementation choices.

I installed and configured the local Ollama model, ran the assistant, investigated retrieval and answer-verification failures, modified the implementation and repeatedly ran the automated test suite.

The final implementation passed all 13 available automated tests.

## Research

See [RESEARCH.md](RESEARCH.md) for the comparison of chunking and retrieval methods, refusal strategy, evaluation results and limitations.
