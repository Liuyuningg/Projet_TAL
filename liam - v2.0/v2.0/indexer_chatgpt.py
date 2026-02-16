import math
import json
from pathlib import Path
from collections import Counter, defaultdict


class Index:
    def __init__(self, articles_dir="Articles"):
        self.articles_path = Path.cwd() / articles_dir

    # ---------- Text processing ----------
    @staticmethod
    def parse(word: str) -> str:
        """Lowercase and keep only alphabetic characters."""
        return "".join(c for c in word.lower() if c.isalpha())

    def tokenize(self, text: str):
        """Yield parsed words from text."""
        for word in text.split():
            parsed = self.parse(word)
            if parsed:
                yield parsed

    # ---------- Vocabulary ----------
    def get_words(self):
        """Return the full vocabulary set."""
        vocab = set()

        for file in self.articles_path.iterdir():
            text = file.read_text(encoding="utf-8")
            vocab.update(self.tokenize(text))

        return vocab

    # ---------- Term counts ----------
    def get_all_files_tc(self):
        """Return term counts for each file."""
        vocab = self.get_words()
        word_freqs = {}

        for file in self.articles_path.iterdir():
            text = file.read_text(encoding="utf-8")
            word_freqs[file.name] = Counter(self.tokenize(text))
        print(word_freqs)
        for word in vocab:
                if word not in word_freqs[file.name]:
                    word_freqs[file.name][word] = 0
                else:
                    pass
        print(word_freqs)

        return word_freqs

    # ---------- Term frequency ----------
    @staticmethod
    def compute_tf(word_freqs):
        """Convert raw counts to TF."""
        tf = {}

        for file, counts in word_freqs.items():
            total = sum(counts.values()) or 1
            tf[file] = {word: c / total for word, c in counts.items()}

        return tf

    # ---------- Inverse document frequency ----------
    @staticmethod
    def compute_idf(word_freqs):
        """Compute IDF for each word."""
        doc_count = len(word_freqs)
        df = Counter()

        # count documents containing each word
        for counts in word_freqs.values():
            df.update(counts.keys())

        return {
            word: math.log(doc_count / df[word])
            for word in df
            if df[word] > 0
        }

    # ---------- TF-IDF ----------
    def compute_tf_idf(self):
        word_counts = self.get_all_files_tc()
        tf = self.compute_tf(word_counts)
        idf = self.compute_idf(word_counts)

        tf_idf = defaultdict(dict)

        for file, tf_words in tf.items():
            for word, tf_val in tf_words.items():
                tf_idf[file][word] = tf_val * idf.get(word, 0.0)

        return tf_idf

    # ---------- Sorting ----------
    @staticmethod
    def order(tf_idf):
        """Sort words in each article by TF-IDF score (descending)."""
        return {
            file: dict(sorted(words.items(), key=lambda x: x[1], reverse=True))
            for file, words in tf_idf.items()
        }


# ---------- Run ----------
index = Index()

words = list(index.get_words())
tf_idf = index.order(index.compute_tf_idf())

with open("words.json", "w", encoding="utf-8") as f:
    json.dump(words, f, ensure_ascii=False, indent=2)

with open("tf_idf2.json", "w", encoding="utf-8") as f:
    json.dump(tf_idf, f, ensure_ascii=False, indent=2)

