import json
import math
import numpy as np
from typing import List, Dict, Any, Tuple
from collections import Counter
import re

class VectorStoreService:
    """
    Lightweight, high-performance semantic retrieval engine.
    Supports cosine similarity over dense / normalized TF-IDF and SBERT-compatible embeddings.
    """
    def __init__(self):
        self._stopwords = {
            "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", 
            "aren't", "as", "at", "be", "because", "been", "before", "being", "below", "between", "both", 
            "but", "by", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", 
            "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", 
            "has", "hasn't", "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here", 
            "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", 
            "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", 
            "me", "more", "most", "mustn't", "my", "myself", "no", "nor", "not", "of", "off", "on", 
            "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own", 
            "same", "shan't", "she", "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", 
            "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", "then", 
            "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", 
            "those", "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we", 
            "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when", "when's", 
            "where", "where's", "which", "while", "who", "who's", "whom", "why", "why's", "with", 
            "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours"
        }

    def tokenize(self, text: str) -> List[str]:
        words = re.findall(r"\b[a-zA-Z0-9_\-]{2,}\b", text.lower())
        return [w for w in words if w not in self._stopwords]

    def compute_embedding(self, text: str, vocab: Dict[str, int], idf: Dict[str, float]) -> List[float]:
        """Generates a dense normalized TF-IDF vector representing semantic text content."""
        tokens = self.tokenize(text)
        if not tokens or not vocab:
            return [0.0] * len(vocab)
        
        counts = Counter(tokens)
        vec = np.zeros(len(vocab), dtype=np.float32)
        for token, count in counts.items():
            if token in vocab:
                idx = vocab[token]
                tf = 1.0 + math.log(count)
                vec[idx] = tf * idf.get(token, 1.0)
                
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def build_vocabulary(self, corpus: List[str], max_features: int = 1536) -> Tuple[Dict[str, int], Dict[str, float]]:
        """Builds vocabulary and IDF statistics across corpus."""
        doc_count = len(corpus)
        if doc_count == 0:
            return {}, {}
            
        doc_freq = Counter()
        for doc in corpus:
            unique_words = set(self.tokenize(doc))
            for word in unique_words:
                doc_freq[word] += 1
                
        # Select top max_features by frequency
        most_common = doc_freq.most_common(max_features)
        vocab = {word: idx for idx, (word, _) in enumerate(most_common)}
        
        idf = {}
        for word in vocab:
            idf[word] = math.log((1.0 + doc_count) / (1.0 + doc_freq[word])) + 1.0
            
        return vocab, idf

    def cosine_similarity(self, vec_a: List[float], vec_b: List[float]) -> float:
        if not vec_a or not vec_b or len(vec_a) != len(vec_b):
            return 0.0
        a = np.array(vec_a, dtype=np.float32)
        b = np.array(vec_b, dtype=np.float32)
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot / (norm_a * norm_b))

    def search_top_k(
        self, 
        query: str, 
        chunks: List[Dict[str, Any]], 
        k: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Performs Top-K Semantic Similarity Retrieval using vector similarity + keyword bonus.
        """
        if not chunks:
            return []
            
        # Collect corpus to build vocab if chunks have raw content
        corpus = [c["content"] for c in chunks] + [query]
        vocab, idf = self.build_vocabulary(corpus, max_features=1536)
        query_vec = self.compute_embedding(query, vocab, idf)
        query_tokens = set(self.tokenize(query))
        
        scored_chunks = []
        for c in chunks:
            content = c["content"]
            chunk_vec = self.compute_embedding(content, vocab, idf)
            cos_sim = self.cosine_similarity(query_vec, chunk_vec)
            
            # Semantic booster: section relevance bonus
            section_bonus = 0.0
            sec = str(c.get("section_type", "")).lower()
            if "abstract" in sec or "conclusion" in sec:
                section_bonus = 0.05
            elif "method" in sec or "result" in sec:
                section_bonus = 0.03
                
            chunk_tokens = set(self.tokenize(content))
            overlap_ratio = len(query_tokens.intersection(chunk_tokens)) / max(1, len(query_tokens))
            
            final_score = (0.75 * cos_sim) + (0.20 * overlap_ratio) + section_bonus
            # Bound between 0.0 and 1.0
            final_score = round(min(1.0, max(0.0, final_score)), 4)
            
            scored_chunks.append({
                **c,
                "similarity_score": final_score
            })
            
        scored_chunks.sort(key=lambda x: x["similarity_score"], reverse=True)
        return scored_chunks[:k]

vector_store = VectorStoreService()
