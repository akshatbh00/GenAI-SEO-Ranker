"""
data_processing/retriever.py  —  RETRIEVAL
"""

import re
import math
from collections import Counter


class Retriever:

    def __init__(self, chunks: list[dict]):
        self.chunks = chunks
        self._build_index()
        print(f"\n🔍 [RETRIEVAL] TF-IDF index built over {len(chunks)} chunks")

    def get_relevant_chunks(self, query: str, top_k: int = 20) -> list[dict]:
        query_counter = Counter(self._tokenize(query))
        scored = [(self._score(query_counter, i), i) for i in range(len(self.chunks))]
        scored.sort(reverse=True)
        top_indices = sorted(i for _, i in scored[:top_k])
        selected = [self.chunks[i] for i in top_indices]
        total_chars = sum(len(c["text"]) for c in selected)
        print(f"   📎 {len(selected)} chunks retrieved (~{total_chars // 4:,} tokens sent to Claude)")
        return selected

    def _build_index(self):
        N = len(self.chunks)
        self.tf_scores = []
        doc_freq: Counter = Counter()
        for chunk in self.chunks:
            tokens = self._tokenize(chunk["text"])
            counts = Counter(tokens)
            total = len(tokens) or 1
            self.tf_scores.append({t: c / total for t, c in counts.items()})
            for term in counts:
                doc_freq[term] += 1
        self.idf = {term: math.log((N + 1) / (df + 1)) + 1 for term, df in doc_freq.items()}

    def _score(self, query_counter: Counter, chunk_index: int) -> float:
        tf = self.tf_scores[chunk_index]
        total = sum(query_counter.values()) or 1
        return sum(
            (c / total) * tf[t] * (self.idf[t] ** 2)
            for t, c in query_counter.items()
            if t in tf and t in self.idf
        )

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        stopwords = {
            "the","a","an","and","or","but","in","on","at","to","for","of",
            "with","is","are","was","be","it","this","that","as","by","from",
            "not","have","has","had","will","can","if","you","your","we",
            "our","they","their","its","also","all",
        }
        return [t for t in re.findall(r"[a-z0-9]+", text.lower())
                if t not in stopwords and len(t) > 1]