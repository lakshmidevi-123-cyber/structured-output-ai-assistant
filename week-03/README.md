# Week 03 — Semantic Document Search Engine

An offline search demo over eight fictional workshop records. It compares exact-word Jaccard matching with a small, transparent synonym-to-concept vectorizer. **This is a teaching mock, not a trained embedding model or actual OpenAI/Gemini inference.**

## Run

Python 3.10 or newer; standard library only. From the repository root:

```powershell
cd week-03
python --version
python semantic_search.py
python -m unittest discover -s tests -v
```

## Data and design

`data/workshops.json` contains eight fictional entries with ID, title, category, date, and description. Titles and descriptions are searchable text. ID, category, and date are metadata for display and filtering. The search demo uses the title and description to create sparse concept-count vectors from a hand-built synonym list, then ranks them with cosine similarity. It hides the top result below a threshold. Exact-word Jaccard is included as a lexical baseline. Query cases live separately in `data/search_queries.json`.

The concept vectorizer is deliberately small and inspectable. It demonstrates how paraphrase terms can map to one concept, but it cannot understand words outside its curated list; a production semantic engine should use a real embedding model. See `embedding_pseudocode.md` for provider-neutral OpenAI/Gemini-style indexing pseudocode and metadata practices. No API keys or network access are needed for this project.

## Vector and metric exercise

Use query point **q = (1, 0)** and workshop points **A = (1, 1)**, **B = (0, 1)**:

```text
y
1   B(0,1)     A(1,1)
    ───────────────
0   q(1,0) ───────── x
```

Cosine(q,A) = 1/√2 ≈ 0.7071; cosine(q,B) = 0. Euclidean distance(q,A) = 1; distance(q,B) = √2 ≈ 1.4142. Both metrics rank A closer for this example, though cosine emphasizes direction and Euclidean distance also reflects magnitude.

## Observations and limits

- Paraphrases such as “charts tell a story” can match “narrative presentation” in the curated concept vector while exact-word overlap stays small.
- Category/date/title are useful metadata filters; description and title are content to embed in a real vector database.
- A bicycle repair query should be hidden because it is unrelated. The display threshold and synonym map are illustrative, and results depend on that manual map.

See `evaluation.csv` for actual outputs from the included test run. `samples/` stores the recorded console output.
