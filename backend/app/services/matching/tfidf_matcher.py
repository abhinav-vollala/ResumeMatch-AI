"""Classical TF-IDF lexical similarity engine using scikit-learn."""

import re
from typing import Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class TfidfMatcher:
    """Calculates n-gram TF-IDF cosine similarity between resume and job description."""

    def __init__(self):
        self.vectorizer = TfidfVectorizer(
            stop_words="english",
            ngram_range=(1, 2),
            sublinear_tf=True,
            token_pattern=r"(?u)\b[a-zA-Z0-9_.+#-]+\b",
            lowercase=True,
        )

    def calculate_similarity(self, resume_text: str, job_text: str) -> Tuple[float, float]:
        """
        Computes cosine similarity between TF-IDF representations.

        Returns:
            Tuple of (raw_cosine_sim, normalized_score_0_to_100)
        """
        if not resume_text or not resume_text.strip() or not job_text or not job_text.strip():
            return 0.0, 0.0

        clean_resume = self._clean_text(resume_text)
        clean_job = self._clean_text(job_text)

        if not clean_resume or not clean_job:
            return 0.0, 0.0

        try:
            tfidf_matrix = self.vectorizer.fit_transform([clean_resume, clean_job])
            similarity = float(cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0])

            # Safety bounds
            similarity = max(0.0, min(1.0, similarity))

            # Scale to 0-100. TF-IDF on long documents typically ranges 0.15 - 0.70.
            # We apply a gentle sigmoid-like scaling to make 0.50+ reflect high lexical overlap:
            # S_norm = min(100, round((similarity / 0.65) * 100, 1)) if desired, or direct percentage
            # We use direct scaled percentage with min/max safety:
            normalized_score = round(min(100.0, similarity * 100.0), 1)

            return similarity, normalized_score

        except Exception:
            # Fallback in case of singular matrix or vocabulary errors
            return 0.0, 0.0

    def _clean_text(self, text: str) -> str:
        """Preprocess text for TF-IDF."""
        # Replace multiple whitespaces
        text = re.sub(r"\s+", " ", text.lower().strip())
        return text


_tfidf_matcher = None


def get_tfidf_matcher() -> TfidfMatcher:
    """Singleton getter for TfidfMatcher."""
    global _tfidf_matcher
    if _tfidf_matcher is None:
        _tfidf_matcher = TfidfMatcher()
    return _tfidf_matcher
