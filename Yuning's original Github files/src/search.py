"""
search.py

Online retrieval stage (teacher's Part 2: "utilisation du moteur").
Loads the offline index (built by indexer.py) and performs retrieval:

1) Tokenize query using the SAME tokenize() as indexing
2) Use inverted index to get candidate documents (no full scan!)
3) Score candidates with a TF-IDF vector model
4) Return top-k ranked results

Run examples (from project root):
  python src/search.py "bm25 academic search ranking" --k 10
  python src/search.py --query "popularity bias citations" --k 5 --cosine
  python src/search.py "intelligence artificielle" --lang fr --remove-stopwords
"""

from __future__ import annotations

import argparse
import json
import math
import os
from collections import Counter, defaultdict
from typing import Dict, List, Tuple

from text_utils import tokenize


# --------------------------
# Helpers: load JSON files
# --------------------------
def load_json(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_index(index_dir: str) -> Tuple[dict, dict, dict, dict, dict | None]:
    """
    Load index artifacts created by indexer.py.

    Returns:
      inverted_index, idf, doc_len, doc_meta, doc_norm(optional)
    """
    inverted_index = load_json(os.path.join(index_dir, "inverted_index.json"))
    idf = load_json(os.path.join(index_dir, "idf.json"))
    doc_len = load_json(os.path.join(index_dir, "doc_len.json"))
    doc_meta = load_json(os.path.join(index_dir, "doc_meta.json"))

    doc_norm_path = os.path.join(index_dir, "doc_norm.json")
    doc_norm = load_json(doc_norm_path) if os.path.exists(doc_norm_path) else None

    return inverted_index, idf, doc_len, doc_meta, doc_norm


# --------------------------
# Core scoring (TF-IDF)
# --------------------------
def compute_query_weights(query_tokens: List[str], idf: Dict[str, float]) -> Tuple[Dict[str, float], float]:
    """
    Compute TF-IDF weights for the query:
      w_q(t) = tf_q(t) * idf(t)

    Returns:
      - q_weights: term -> weight
      - q_norm: ||q|| (L2 norm), useful if cosine=True
    """
    tf_q = Counter(query_tokens)
    q_weights: Dict[str, float] = {}
    s = 0.0
    for term, tf in tf_q.items():
        if term not in idf:
            continue
        w = float(tf) * float(idf[term])
        q_weights[term] = w
        s += w * w
    return q_weights, math.sqrt(s)


def score_candidates_tfidf(
    q_weights: Dict[str, float],
    inverted_index: Dict[str, Dict[str, int]],
    idf: Dict[str, float],
) -> Dict[str, float]:
    """
    Compute dot-product scores between query vector and document TF-IDF vectors.

    Document weight:
      w_d(t) = tf_d(t) * idf(t)

    Dot product:
      score(d) = sum_{t in query} w_q(t) * w_d(t)
               = sum_{t in query} (tf_q(t)*idf(t)) * (tf_d(t)*idf(t))
               = sum_{t in query} tf_q(t) * tf_d(t) * idf(t)^2

    Implementation: iterate over query terms and their postings lists.
    """
    scores: Dict[str, float] = defaultdict(float)

    for term, wq in q_weights.items():
        postings = inverted_index.get(term)
        if not postings:
            continue

        # doc-side weight uses idf(term) as well
        term_idf = float(idf.get(term, 0.0))

        for doc_id, tf_d in postings.items():
            wd = float(tf_d) * term_idf
            scores[doc_id] += wq * wd

    return dict(scores)


def apply_cosine_normalization(
    scores: Dict[str, float],
    q_norm: float,
    doc_norm: Dict[str, float] | None,
    inverted_index: Dict[str, Dict[str, int]],
    idf: Dict[str, float],
    q_terms: List[str],
) -> Dict[str, float]:
    """
    Convert dot-product to cosine similarity:
      cos(q, d) = dot(q,d) / (||q|| * ||d||)

    If doc_norm is not provided on disk, we compute ||d|| on the fly
    for scored documents (only candidates), using TF-IDF weights.
    """
    if q_norm == 0.0:
        return scores  # nothing to normalize

    # If doc_norm is missing, compute norms for candidate docs on the fly
    if doc_norm is None:
        candidate_ids = list(scores.keys())
        doc_norm = {}

        # To compute ||d|| exactly, we'd need all terms in each doc.
        # But we only have postings lists. We can compute exact norms if we had
        # doc_term_counts stored. Since we don't, we approximate norms using only
        # query terms. This is acceptable for a project baseline, but if you want
        # exact cosine norms, build and save doc_norm in indexer.py (--compute-norms).
        for doc_id in candidate_ids:
            s = 0.0
            for t in q_terms:
                postings = inverted_index.get(t)
                if not postings or doc_id not in postings:
                    continue
                tf_d = float(postings[doc_id])
                w = tf_d * float(idf.get(t, 0.0))
                s += w * w
            doc_norm[doc_id] = math.sqrt(s) if s > 0 else 0.0

    # Normalize
    normalized: Dict[str, float] = {}
    for doc_id, dot in scores.items():
        dn = float(doc_norm.get(doc_id, 0.0))
        if dn == 0.0:
            continue
        normalized[doc_id] = dot / (q_norm * dn)
    return normalized


# --------------------------
# Search pipeline
# --------------------------
def search(
    query: str,
    *,
    index_dir: str,
    k: int = 10,
    lang: str = "en",
    remove_stopwords: bool = False,
    keep_numbers: bool = True,
    min_len: int = 2,
    cosine: bool = False,
) -> List[Tuple[str, float]]:
    inverted_index, idf, doc_len, doc_meta, doc_norm = load_index(index_dir)

    # 1) tokenize query (MUST be consistent with indexing)
    q_tokens = tokenize(
        query,
        lang=lang,
        remove_stopwords=remove_stopwords,
        keep_numbers=keep_numbers,
        min_len=min_len,
    )

    # 2) compute query weights
    q_weights, q_norm = compute_query_weights(q_tokens, idf)

    # 3) score candidates using postings lists (no full scan)
    scores = score_candidates_tfidf(q_weights, inverted_index, idf)

    # 4) optional cosine normalization
    if cosine:
        scores = apply_cosine_normalization(scores, q_norm, doc_norm, inverted_index, idf, q_tokens)

    # 5) sort and return top-k
    ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
    return ranked[:k]


def format_result_line(rank: int, doc_id: str, score: float, doc_meta: dict) -> str:
    meta = doc_meta.get(doc_id, {})
    title = meta.get("title", "")
    year = meta.get("year", None)
    citations = meta.get("citations", None)

    parts = [f"{rank}) {doc_id}", f"score={score:.6f}"]
    if title:
        parts.append(title)
    if year is not None:
        parts.append(f"({year})")
    if citations is not None:
        parts.append(f"cites={citations}")
    return "  ".join(parts)


def main() -> None:
    
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    parser = argparse.ArgumentParser(description="Search using an inverted index + TF-IDF scoring.")
    parser.add_argument("query", nargs="?", default=None, help="Query string")
    parser.add_argument("--query", dest="query_kw", default=None, help="Query string (alternative)")
    parser.add_argument("--index-dir", default=os.path.join(ROOT, "index"), help="Directory containing index files")
    parser.add_argument("--k", type=int, default=10, help="Return top-k documents")

    # Must match indexing settings as much as possible
    parser.add_argument("--lang", default="en", help="en/fr (affects stopwords in tokenize)")
    parser.add_argument("--remove-stopwords", action="store_true", help="Remove stopwords for query tokenization")
    parser.add_argument("--no-numbers", action="store_true", help="Drop purely numeric tokens for query tokenization")
    parser.add_argument("--min-len", type=int, default=2, help="Minimum token length")

    parser.add_argument("--cosine", action="store_true", help="Use cosine similarity instead of dot product")

    args = parser.parse_args()
    # Make index_dir robust: if relative, resolve from project root
    index_dir = args.index_dir
    if not os.path.isabs(index_dir):
        index_dir = os.path.join(ROOT, index_dir)


    query = args.query_kw if args.query_kw is not None else args.query
    if not query:
        raise SystemExit("Please provide a query, e.g. python src/search.py \"bm25 ranking\"")

    results = search(
        query,
        index_dir=index_dir,
        k=args.k,
        lang=args.lang,
        remove_stopwords=args.remove_stopwords,
        keep_numbers=not args.no_numbers,
        min_len=args.min_len,
        cosine=args.cosine,
    )

    # Load meta once for display
    doc_meta = load_json(os.path.join(index_dir, "doc_meta.json"))

    if not results:
        print("No results. (Maybe the query terms are not in the vocabulary.)")
        return

    for i, (doc_id, score) in enumerate(results, start=1):
        print(format_result_line(i, doc_id, score, doc_meta))


if __name__ == "__main__":
    main()
