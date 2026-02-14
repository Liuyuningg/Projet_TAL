import os
import json
import re
from typing import Dict, List


HEADER_RE = re.compile(r"^([A-Za-z][A-Za-z ]+):\s*(.*)$")  # e.g. "Abstract: ...."


def parse_structured_txt(text: str) -> Dict[str, str]:
    """
    Parse a paper-like txt with section headers like:
    Title: ...
    Abstract: ...
    Introduction:
    ...
    Methods:
    ...
    Returns a dict: {"Title": "...", "Abstract": "...", ...}
    """
    sections: Dict[str, List[str]] = {}
    current_section = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()

        m = HEADER_RE.match(line)
        if m:
            # New section starts
            current_section = m.group(1).strip()
            first_content = m.group(2).strip()
            sections[current_section] = []
            if first_content:
                sections[current_section].append(first_content)
            continue

        # Normal content line
        if current_section is not None:
            if line.strip():  # skip empty lines
                sections[current_section].append(line.strip())

    # join lines
    return {k: "\n".join(v).strip() for k, v in sections.items()}


def build_index_text(sec: Dict[str, str], mode: str = "title_abstract") -> str:
    """
    Choose what to index.
    mode:
      - "title_abstract": only Title + Abstract
      - "all": all sections concatenated
    """
    if mode == "all":
        parts = []
        for key in ["Title", "Abstract", "Introduction", "Methods", "Results", "Discussion", "Conclusion"]:
            if key in sec and sec[key].strip():
                parts.append(sec[key].strip())
        return "\n\n".join(parts).strip()

    # default: title + abstract
    parts = []
    if sec.get("Title", "").strip():
        parts.append(sec["Title"].strip())
    if sec.get("Abstract", "").strip():
        parts.append(sec["Abstract"].strip())
    return "\n\n".join(parts).strip()


def folder_to_jsonl(input_dir: str, output_path: str, index_mode: str = "title_abstract") -> None:
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as out:
        for fname in sorted(os.listdir(input_dir)):
            if not fname.lower().endswith(".txt"):
                continue

            fpath = os.path.join(input_dir, fname)
            if not os.path.isfile(fpath):
                continue

            doc_id = os.path.splitext(fname)[0]  # stable doc_id from filename

            with open(fpath, "r", encoding="utf-8") as f:
                raw = f.read()

            sec = parse_structured_txt(raw)

            title = sec.get("Title", doc_id).strip() or doc_id
            abstract = sec.get("Abstract", "").strip()
            intro = sec.get("Introduction", "").strip()

            record = {
                "doc_id": doc_id,
                "title": title,
                "abstract": abstract,
                "introduction": intro,
                "sections": sec,  # keep everything (useful later)
                "text": build_index_text(sec, mode=index_mode),  # the actual indexed text
                "source_file": fname,
            }
            out.write(json.dumps(record, ensure_ascii=False) + "\n")

    print(f"✅ Wrote {output_path}")


if __name__ == "__main__":
    import os

    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    input_dir = os.path.join(ROOT, "data", "Articles")
    output_path = os.path.join(ROOT, "data", "docs.jsonl")

    if not os.path.isdir(input_dir):
        raise SystemExit(f"❌ Input folder not found: {input_dir}")

    folder_to_jsonl(input_dir, output_path, index_mode="title_abstract")
    print(f"✅ Wrote {output_path}")

