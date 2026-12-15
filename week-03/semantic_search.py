"""Small offline semantic-search teaching demo using curated synonym vectors."""
from __future__ import annotations

import argparse
import json
import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# This hand-built lexicon is a transparent semantic stand-in, not a trained model.
CONCEPTS = {
    "data_storytelling": {"chart", "charts", "graph", "graphs", "visual", "visuals", "visualization",
        "visualizations", "story", "storytelling", "narrative", "tell", "compelling", "presentation",
        "presentations", "communicate", "insight", "insights", "analysis", "data"},
    "public_speaking": {"audience", "audiences", "crowd", "group", "talk", "talking", "speech", "speeches",
        "speak", "speaking", "speaker", "stage", "oratory"},
    "speaking_confidence": {"nerves", "nervous", "anxiety", "anxious", "calm", "steady", "confidence",
        "confident", "breathing", "rehearsal", "rehearse", "fear"},
    "spreadsheet_automation": {"spreadsheet", "spreadsheets", "excel", "repetitive", "automate", "automation",
        "automating", "formula", "formulas", "calculation", "calculations", "python", "script", "scripts", "manual", "hand"},
}
ALIAS_TO_CONCEPT = {alias: concept for concept, aliases in CONCEPTS.items() for alias in aliases}
DISPLAY_THRESHOLD = 0.12


def tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.casefold())


def lexical_tokens(text: str) -> set[str]:
    return set(tokens(text))


def concept_vector(text: str) -> Counter[str]:
    return Counter(ALIAS_TO_CONCEPT.get(token, token) for token in tokens(text))


def cosine(left: dict[str, float], right: dict[str, float]) -> float:
    common = left.keys() & right.keys()
    dot = sum(left[key] * right[key] for key in common)
    left_norm = math.sqrt(sum(value * value for value in left.values()))
    right_norm = math.sqrt(sum(value * value for value in right.values()))
    return dot / (left_norm * right_norm) if left_norm and right_norm else 0.0


def jaccard(left: set[str], right: set[str]) -> float:
    union = left | right
    return len(left & right) / len(union) if union else 0.0


def lexical_score(query: str, record: dict) -> float:
    return jaccard(lexical_tokens(query), lexical_tokens(record["title"] + " " + record["description"]))


def semantic_score(query: str, record: dict) -> float:
    return cosine(concept_vector(query), concept_vector(record["title"] + " " + record["description"]))


def search(query: str, records: list[dict], threshold: float = DISPLAY_THRESHOLD) -> dict:
    ranked = sorted(records, key=lambda rec: (-semantic_score(query, rec), rec["id"]))
    best = ranked[0] if ranked else None
    score = semantic_score(query, best) if best else 0.0
    return {"query": query, "best": best, "score": score, "display": bool(best and score >= threshold)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", default="data/search_queries.json")
    args = parser.parse_args()
    records = json.loads((ROOT / "data/workshops.json").read_text(encoding="utf-8"))
    queries = json.loads((ROOT / args.queries).read_text(encoding="utf-8"))
    print("Execution mode: OFFLINE CURATED CONCEPT VECTORS (no model or network call)")
    print(f"Indexed records: {len(records)}; searchable text: title + description; metadata: id, category, date, title")
    for item in queries:
        result = search(item["query"], records)
        best = result["best"]
        title = best["title"] if best else "(none)"
        print(f"{item['id']}: {title} | score={result['score']:.3f} | "
              f"{'DISPLAY' if result['display'] else 'HIDE'} | expected="
              f"{item['expected_id'] or 'no result'}")
    v1, v2, v3 = (1, 0), (1, 1), (0, 1)
    print(f"Vector demo: cosine{v1},{v2}={cosine({'x':1,'y':0},{'x':1,'y':1}):.4f}; "
          f"cosine{v1},{v3}={cosine({'x':1,'y':0},{'x':0,'y':1}):.4f}; "
          f"Euclidean distances={math.dist(v1,v2):.4f},{math.dist(v1,v3):.4f}")
    paraphrases = [("How can I make charts tell a compelling story?", "WS01"),
                   ("How can I present data as a memorable narrative?", "WS01")]
    target = next(rec for rec in records if rec["id"] == "WS01")
    for query, expected in paraphrases:
        print(f"Paraphrase: lexical={lexical_score(query,target):.3f}; "
              f"concept-vector={semantic_score(query,target):.3f}; expected={expected}")


if __name__ == "__main__":
    main()
