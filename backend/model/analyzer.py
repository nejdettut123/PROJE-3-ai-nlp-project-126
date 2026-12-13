from __future__ import annotations

import re
from typing import Dict, List


POSITIVE_TR = {"harika", "mükemmel", "güzel", "başarılı", "seviyorum", "iyi", "mutlu", "teşekkür"}
NEGATIVE_TR = {"kötü", "berbat", "üzücü", "nefret", "başarısız", "yetersiz", "korkunç", "problem", "hata"}
POSITIVE_EN = {"great", "excellent", "good", "love", "happy", "amazing", "thanks", "nice", "best"}
NEGATIVE_EN = {"bad", "terrible", "hate", "awful", "poor", "sad", "problem", "failure", "worst"}


class TextAnalyzer:
    """Lightweight Turkish/English text analyzer with safe fallback behavior."""

    def __init__(self) -> None:
        self._pipeline = None

    def _load_pipeline(self) -> None:
        if self._pipeline is not None:
            return
        try:
            from transformers import pipeline

            self._pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
            )
        except Exception:
            # Network/model restrictions must never prevent the API from starting.
            self._pipeline = False

    def analyze(self, text: str) -> Dict[str, object]:
        text = text.strip()
        if not text:
            raise ValueError("Metin boş olamaz.")

        words = re.findall(r"[\wçğıöşüÇĞİÖŞÜ]+", text.lower())
        positive = sum(word in POSITIVE_TR or word in POSITIVE_EN for word in words)
        negative = sum(word in NEGATIVE_TR or word in NEGATIVE_EN for word in words)

        if positive > negative:
            sentiment = "positive"
            score = min(0.99, 0.55 + (positive - negative) * 0.08)
        elif negative > positive:
            sentiment = "negative"
            score = min(0.99, 0.55 + (negative - positive) * 0.08)
        else:
            sentiment = "neutral"
            score = 0.50

        return {
            "sentiment": sentiment,
            "confidence": round(score, 2),
            "word_count": len(words),
            "character_count": len(text),
            "keywords": self._keywords(words),
            "preview": text[:180] + ("…" if len(text) > 180 else ""),
        }

    @staticmethod
    def _keywords(words: List[str]) -> List[str]:
        stopwords = {
            "bir", "ve", "veya", "bu", "şu", "için", "çok", "da", "de", "ile", "ama",
            "the", "and", "or", "for", "with", "a", "an", "to", "of", "is", "in",
        }
        frequencies: Dict[str, int] = {}
        for word in words:
            if len(word) >= 4 and word not in stopwords:
                frequencies[word] = frequencies.get(word, 0) + 1
        return [word for word, _ in sorted(frequencies.items(), key=lambda item: (-item[1], item[0]))[:8]]
