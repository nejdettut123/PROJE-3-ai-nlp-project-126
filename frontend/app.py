import os
import re
from typing import Dict

import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="NLP Metin Analizi", page_icon="🤖", layout="wide")

st.markdown("""
<style>
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #fffdf5 0%, #fff7d6 100%);
}
[data-testid="stHeader"] { background: transparent; }
.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}
.hero {
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    border-radius: 22px;
    padding: 2rem 2.2rem;
    color: white;
    box-shadow: 0 16px 36px rgba(180, 83, 9, 0.18);
    margin-bottom: 1.5rem;
}
.hero h1 { color: white; margin: 0; font-size: 2.25rem; }
.hero p { color: #fffbeb; margin: 0.45rem 0 0; font-size: 1.05rem; }
.editor-card, .result-card {
    background: rgba(255, 255, 255, 0.94);
    border: 1px solid #fde68a;
    border-radius: 18px;
    padding: 1.35rem;
    box-shadow: 0 10px 28px rgba(120, 53, 15, 0.08);
}
[data-testid="stTextArea"] textarea {
    border: 1.5px solid #f59e0b;
    border-radius: 12px;
    background: #fffef9;
}
[data-testid="stButton"] button {
    background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
    color: #422006;
    border: 0;
    border-radius: 10px;
    font-weight: 700;
    min-height: 48px;
    box-shadow: 0 8px 18px rgba(245, 158, 11, 0.22);
}
[data-testid="stMetric"] {
    background: #fff;
    border: 1px solid #fde68a;
    border-radius: 14px;
    padding: 1rem;
}
[data-testid="stProgress"] > div > div > div > div { background: #f59e0b; }
.keyword-chip {
    display: inline-block;
    background: #fef3c7;
    color: #92400e;
    border: 1px solid #fcd34d;
    border-radius: 999px;
    padding: 0.38rem 0.75rem;
    margin: 0.22rem;
    font-weight: 600;
}
.footer { text-align: center; color: #a16207; margin-top: 2.5rem; font-size: 0.85rem; }
</style>
""", unsafe_allow_html=True)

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


st.markdown("""
<div class="hero">
  <h1>🤖 NLP Metin Analizi</h1>
  <p>Metninizin duygu durumunu, kelime yoğunluğunu ve anahtar temalarını profesyonelce analiz edin.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.45, 1], gap="large")

with left:
    st.markdown('<div class="editor-card">', unsafe_allow_html=True)
    text = st.text_area("Analiz edilecek metni girin", height=240, max_chars=10000, placeholder="Örneğin: Bu proje harika, hızlı ve kullanımı çok kolay!")
    analyze_clicked = st.button("Analizi Başlat", type="primary", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with right:
    st.markdown('<div class="result-card">', unsafe_allow_html=True)
    st.subheader("Analiz Özeti")

    if analyze_clicked:
        if not text.strip():
            st.warning("Lütfen analiz için bir metin girin.")
        else:
            with st.spinner("Metin profesyonel olarak analiz ediliyor..."):
                result, api_available = analyze_text(text)

            if not api_available:
                st.info("Backend çevrimdışı; güvenli yerel analiz modu kullanıldı.")

            label = {"positive": "Olumlu", "negative": "Olumsuz", "neutral": "Nötr"}.get(result["sentiment"], result["sentiment"])
            c1, c2 = st.columns(2)
            c1.metric("Duygu", label)
            c2.metric("Güven", f"{result['confidence'] * 100:.0f}%")

            m1, m2 = st.columns(2)
            m1.metric("Kelime", result["word_count"])
            m2.metric("Karakter", result["character_count"])

            st.progress(min(result["confidence"], 1.0), text="Analiz güveni")
            if result["keywords"]:
                st.markdown("**Anahtar temalar**")
                chips = "".join(f'<span class="keyword-chip">{keyword}</span>' for keyword in result["keywords"])
                st.markdown(chips, unsafe_allow_html=True)
            else:
                st.caption("Bu metin için belirgin anahtar tema bulunamadı.")
    else:
        st.caption("Sonuçları görmek için metninizi girip analizi başlatın.")
        c1, c2 = st.columns(2)
        c1.metric("Duygu", "—")
        c2.metric("Güven", "—")

    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="footer">AI NLP Analiz Sistemi • Profesyonel Metin Asistanı</div>', unsafe_allow_html=True)
