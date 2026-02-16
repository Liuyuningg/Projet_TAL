"""
text_utils.py

A small collection of text preprocessing utilities to be shared across:
- indexer.py 
- search.py  
- expand.py  
- eval.py    

"""

# src/text_utils.py
import re
import unicodedata
from typing import List, Set, Iterable

STOPWORDS_EN: Set[str] = {
    "the", "a", "an", "and", "or", "but", "to", "of", "in", "on", "for", "with",
    "at", "by", "from", "as", "is", "are", "was", "were", "be", "been", "being",
    "this", "that", "these", "those", "it", "its", "we", "you", "they", "i",
}

STOPWORDS_FR: Set[str] = {
    "le", "la", "les", "un", "une", "des", "du", "de", "d", "et", "ou", "mais",
    "à", "a", "au", "aux", "en", "dans", "sur", "pour", "par", "avec", "sans",
    "ce", "cet", "cette", "ces", "il", "elle", "ils", "elles", "on", "nous", "vous",
    "est", "sont", "été", "être", "était", "étaient",
}

TOKEN_RE = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ]+")

def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text).lower()
    text = text.replace("’", "'").replace("´", "'").replace("`", "'")
    text = text.replace("'", " ")
    for dash in ["-", "–", "—", "―"]:
        text = text.replace(dash, " ")
    text = re.sub(r"\s+", " ", text).strip()
    return text

def tokenize(
    text: str,
    *,
    lang: str = "en",
    remove_stopwords: bool = False,
    keep_numbers: bool = True,
    min_len: int = 2,
) -> List[str]:
    text = normalize_text(text)
    if not text:
        return []
    tokens = TOKEN_RE.findall(text)

    if min_len > 1:
        tokens = [t for t in tokens if len(t) >= min_len]

    if not keep_numbers:
        tokens = [t for t in tokens if not t.isdigit()]

    if remove_stopwords:
        sw = STOPWORDS_FR if lang.lower().startswith("fr") else STOPWORDS_EN
        tokens = [t for t in tokens if t not in sw]

    return tokens

def unique_preserve_order(items: Iterable[str]) -> List[str]:
    seen = set()
    out = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out

