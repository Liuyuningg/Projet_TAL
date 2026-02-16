"""
indexer.py

Offline indexing stage (teacher's Part 1: indexation).
Reads documents from a JSONL file and builds:
- inverted index: term -> {doc_id: tf}
- idf table: term -> idf
- doc length: doc_id -> number of tokens
- doc norm (optional but useful for cosine): doc_id -> L2 norm of TF-IDF vector
- document metadata: doc_id -> {title, year, citations}
- stats/config files for reporting & reproducibility

Input format (JSONL, one JSON per line), e.g.:
{"doc_id":"P001","title":"...","abstract":"...","year":2020,"citations":12}

Run (from project root):
python src/indexer.py
"""

from __future__ import annotations

import argparse
import json
import math
import os
from collections import Counter, defaultdict
from typing import Dict, Iterable, List, Tuple

# Import shared preprocessing (IMPORTANT: keep consistent across index/search/eval)
from text_utils import tokenize


def read_jsonl(path: str) -> List[dict]:
    docs: List[dict] = []
    with open(path, "r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise ValueError(f"Invalid JSON at line {line_no} in {path}: {e}") from e
            docs.append(obj)
    return docs


def safe_get_text(doc: dict, text_fields: List[str]) -> str:
    """
    Build the text used for indexing.
    Priority:
    - if "text" exists, use it
    - otherwise concatenate fields from text_fields (e.g., title + abstract)
    """
    if "text" in doc and isinstance(doc["text"], str) and doc["text"].strip():
        return doc["text"].strip()

    parts: List[str] = []
    for field in text_fields:
        v = doc.get(field, "")
        if isinstance(v, str) and v.strip():
            parts.append(v.strip())
    return " ".join(parts).strip()


def compute_idf(df: Counter, n_docs: int) -> Dict[str, float]:
    """
    Smoothed IDF:
    idf(t) = log((N + 1) / (df(t) + 1)) + 1

    - Common in IR baselines
    - Avoids division by zero
    """
    idf: Dict[str, float] = {}
    for term, docfreq in df.items():
        idf[term] = math.log((n_docs + 1) / (docfreq + 1)) + 1.0
    return idf


def build_index(
    docs: List[dict],
    *,
    lang: str,
    remove_stopwords: bool,
    keep_numbers: bool,
    min_len: int,
    text_fields: List[str],
) -> Tuple[Dict[str, Dict[str, int]], Dict[str, float], Dict[str, int], Dict[str, Counter], Dict[str, dict]]:
    """
    Build core index structures.

    Returns:
    - inverted_index: term -> {doc_id: tf}
    - idf: term -> idf value
    - doc_len: doc_id -> token count
    - doc_term_counts: doc_id -> Counter(term->tf)  (kept for doc_norm computation)
    - doc_meta: doc_id -> {title, year, citations}
    """
    inverted_index: Dict[str, Dict[str, int]] = defaultdict(dict)
    doc_len: Dict[str, int] = {}
    doc_term_counts: Dict[str, Counter] = {}
    doc_meta: Dict[str, dict] = {}

    df: Counter = Counter()

    seen_ids = set()

    for d in docs:
        if "doc_id" not in d:
            raise ValueError("Each document must have a 'doc_id' field.")
        doc_id = str(d["doc_id"])

        if doc_id in seen_ids:
            raise ValueError(f"Duplicate doc_id detected: {doc_id}")
        seen_ids.add(doc_id)

        # Build raw text
        text = safe_get_text(d, text_fields)

        # Tokenize (shared function)
        tokens = tokenize(
            text,
            lang=lang,
            remove_stopwords=remove_stopwords,
            keep_numbers=keep_numbers,
            min_len=min_len,
        )

        doc_len[doc_id] = len(tokens)
        counts = Counter(tokens)
        doc_term_counts[doc_id] = counts

        # Document frequency: count each term once per document
        for term in counts.keys():
            df[term] += 1

        # Inverted index: term -> {doc_id: tf}
        for term, tf in counts.items():
            inverted_index[term][doc_id] = int(tf)

        # Store meta for nicer search output
        doc_meta[doc_id] = {
            "title": d.get("title", ""),
            "year": d.get("year", None),
            "citations": d.get("citations", None),
        }

    idf = compute_idf(df, n_docs=len(docs))
    return dict(inverted_index), idf, doc_len, doc_term_counts, doc_meta


def compute_doc_norms_tfidf(doc_term_counts: Dict[str, Counter], idf: Dict[str, float]) -> Dict[str, float]:
    """
    Optional but useful if later you want cosine similarity:
      score_cosine = dot(q, d) / (||q|| * ||d||)

    Here we precompute ||d|| for TF-IDF weights: w(t,d) = tf(t,d) * idf(t)
    """
    norms: Dict[str, float] = {}
    for doc_id, counts in doc_term_counts.items():
        s = 0.0
        for term, tf in counts.items():
            w = float(tf) * float(idf.get(term, 0.0))
            s += w * w
        norms[doc_id] = math.sqrt(s)
    return norms


def save_json(path: str, obj: object, *, indent: int | None = None) -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=indent)


def main() -> None:
    
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    parser = argparse.ArgumentParser(description="Build inverted index + IDF for vector-based retrieval.")

    parser = argparse.ArgumentParser(description="Build inverted index + IDF for vector-based retrieval.")
    parser.add_argument("--docs", default="data/docs.jsonl", help="Path to docs.jsonl")
    parser.add_argument("--out", default="index", help="Output directory for index files")
    parser.add_argument("--lang", default="en", help="Language for stopwords handling in tokenize (en/fr)")
    parser.add_argument("--remove-stopwords", action="store_true", help="Remove stopwords during tokenization")
    parser.add_argument("--no-numbers", action="store_true", help="Drop purely numeric tokens during tokenization")
    parser.add_argument("--min-len", type=int, default=2, help="Minimum token length")
    parser.add_argument(
        "--text-fields",
        nargs="+",
        default=["title", "abstract"],
        help="Fields to concatenate when building document text (ignored if 'text' field exists)",
    )
    parser.add_argument("--compute-norms", action="store_true", help="Compute and save TF-IDF document norms")
    args = parser.parse_args()

    docs_path = args.docs
    if not os.path.isabs(docs_path):
        docs_path = os.path.join(ROOT, docs_path)

    out_dir = args.out
    if not os.path.isabs(out_dir):
        out_dir = os.path.join(ROOT, out_dir)


    os.makedirs(out_dir, exist_ok=True)

    docs = read_jsonl(docs_path)
    inverted_index, idf, doc_len, doc_term_counts, doc_meta = build_index(
        docs,
        lang=args.lang,
        remove_stopwords=args.remove_stopwords,
        keep_numbers=not args.no_numbers,
        min_len=args.min_len,
        text_fields=args.text_fields,
    )

    # Save core artifacts
    save_json(os.path.join(out_dir, "inverted_index.json"), inverted_index)
    save_json(os.path.join(out_dir, "idf.json"), idf)
    save_json(os.path.join(out_dir, "doc_len.json"), doc_len)
    save_json(os.path.join(out_dir, "doc_meta.json"), doc_meta)

    # Optionally save doc norms for cosine similarity later
    if args.compute_norms:
        doc_norm = compute_doc_norms_tfidf(doc_term_counts, idf)
        save_json(os.path.join(out_dir, "doc_norm.json"), doc_norm)

    # Stats (useful for report)
    total_tokens = sum(doc_len.values()) if doc_len else 0
    avg_doc_len = (total_tokens / len(doc_len)) if doc_len else 0.0
    stats = {
        "num_docs": len(docs),
        "vocab_size": len(inverted_index),
        "total_tokens": total_tokens,
        "avg_doc_len": avg_doc_len,
    }
    save_json(os.path.join(out_dir, "stats.json"), stats, indent=2)

    # Config for reproducibility (also useful for report)
    config = {
        "docs_path": docs_path,
        "out_dir": out_dir,
        "lang": args.lang,
        "remove_stopwords": bool(args.remove_stopwords),
        "keep_numbers": bool(not args.no_numbers),
        "min_len": int(args.min_len),
        "text_fields": list(args.text_fields),
        "compute_norms": bool(args.compute_norms),
    }
    save_json(os.path.join(out_dir, "config.json"), config, indent=2)

    print("✅ Index built successfully!")
    print(f"   Docs: {len(docs)}")
    print(f"   Vocab size: {len(inverted_index)}")
    print(f"   Output: {out_dir}/")
    if args.compute_norms:
        print("   (Saved doc_norm.json for cosine similarity)")


if __name__ == "__main__":
    main()
