import os
import re
from typing import Dict

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="NLP Metin Analizi", page_icon="🤖", layout="wide")

try:
    API_URL = st.secrets["API_URL"].rstrip("/")
except (KeyError, FileNotFoundError):
    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000").rstrip("/")

POSITIVE_TR = {"harika", "mükemmel", "güzel", "başarılı", "seviyorum", "iyi", "mutlu", "teşekkür"}
NEGATIVE_TR = {"kötü", "berbat", "üzücü", "nefret", "başarısız", "yetersiz", "korkunç", "problem", "hata"}
POSITIVE_EN = {"great", "excellent", "good", "love", "happy", "amazing", "thanks", "nice", "best"}
NEGATIVE_EN = {"bad", "terrible", "hate", "awful", "poor", "sad", "problem", "failure", "worst"}


def fallback_analyze(text: str) -> Dict[str, object]:
    words = re.findall(r"[\wçğıöşüÇĞİÖŞÜ]+", text.lower())
    positive = sum(w in POSITIVE_TR or w in POSITIVE_EN for w in words)
    negative = sum(w in NEGATIVE_TR or w in NEGATIVE_EN for w in words)
    if positive > negative:
        sentiment, confidence = "positive", min(0.99, 0.55 + (positive - negative) * 0.08)
    elif negative > positive:
        sentiment, confidence = "negative", min(0.99, 0.55 + (negative - positive) * 0.08)
    else:
        sentiment, confidence = "neutral", 0.50

    stop = {"bir", "ve", "veya", "bu", "şu", "için", "çok", "da", "de", "ile", "ama", "the", "and", "or", "for", "with", "to", "of", "is", "in"}
    freq = {}
    for word in words:
        if len(word) >= 4 and word not in stop:
            freq[word] = freq.get(word, 0) + 1
    keywords = [word for word, _ in sorted(freq.items(), key=lambda item: (-item[1], item[0]))[:8]]
    return {"sentiment": sentiment, "confidence": round(confidence, 2), "word_count": len(words), "character_count": len(text), "keywords": keywords}


def analyze_text(text: str):
    try:
        response = requests.post(f"{API_URL}/api/analyze", json={"text": text}, timeout=10)
        response.raise_for_status()
        return response.json(), True
    except requests.RequestException:
        return fallback_analyze(text), False


st.title("🤖 NLP Metin Analizi")
st.caption("Duygu analizi, kelime sayımı ve anahtar kelime çıkarımı")

text = st.text_area("Analiz edilecek metni girin", height=220, max_chars=10000, placeholder="Örneğin: Bu proje harika ve çok başarılı!")

col1, col2 = st.columns([1, 4])
with col1:
    analyze_clicked = st.button("Analiz Et", type="primary", use_container_width=True)

if analyze_clicked:
    if not text.strip():
        st.warning("Lütfen analiz için bir metin girin.")
    else:
        with st.spinner("Metin analiz ediliyor..."):
            result, api_available = analyze_text(text)

        if not api_available:
            st.info("Backend kullanılamadı; yerel güvenli analiz modülü çalıştı.")

        label = {"positive": "Olumlu", "negative": "Olumsuz", "neutral": "Nötr"}.get(result["sentiment"], result["sentiment"])
        c1, c2, c3 = st.columns(3)
        c1.metric("Duygu", label)
        c2.metric("Güven", f"{result['confidence'] * 100:.0f}%")
        c3.metric("Kelime Sayısı", result["word_count"])

        st.progress(min(result["confidence"], 1.0), text="Analiz güveni")
        if result["keywords"]:
            st.subheader("Anahtar kelimeler")
            st.write(" • ".join(result["keywords"]))
        else:
            st.caption("Bu metin için belirgin anahtar kelime bulunamadı.")
