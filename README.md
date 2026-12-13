# AI NLP Metin Analizi

FastAPI tabanlı bir NLP backend'i ve Streamlit arayüzünden oluşan profesyonel, çok bileşenli bir metin analizi projesidir.

## Özellikler

- Türkçe/İngilizce duygu sınıflandırması
- Kelime ve karakter sayımı
- Anahtar kelime çıkarımı
- Güvenli yerel fallback analizi
- Sağlık kontrolü, CORS ve API doğrulaması
- Streamlit masaüstü/mobil uyumlu arayüzü

## Proje Yapısı

```text
backend/
  app.py
  model/analyzer.py
  requirements.txt
frontend/
  app.py
  requirements.txt
.streamlit/config.toml
.streamlit/secrets.toml.example
.env.example
.gitignore
README.md
```

## Yerel Kurulum

Python 3.10+ önerilir.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r backend\requirements.txt -r frontend\requirements.txt
Copy-Item .env.example .env
```

Backend'i başlatın:

```powershell
python -m uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

Yeni bir terminalde Streamlit'i başlatın:

```powershell
.\.venv\Scripts\Activate.ps1
python -m streamlit run frontend/app.py
```

- Backend dokümantasyonu: http://127.0.0.1:8000/docs
- Sağlık kontrolü: http://127.0.0.1:8000/health
- Arayüz: http://127.0.0.1:8501

## Test

```powershell
python -m pip install pytest
python -m pytest -q
```

## Güvenlik

- `.env` ve `.streamlit/secrets.toml` Git'e eklenmemelidir.
- API anahtarları veya şifreler kaynak koduna yazılmamalıdır.
- Streamlit Community Cloud'da `API_URL` değerini Secrets bölümüne ekleyin.

## Streamlit Community Cloud

1. Depoyu GitHub'a yükleyin.
2. Streamlit Community Cloud'da yeni uygulama oluşturun.
3. Ana dosya olarak `frontend/app.py` seçin.
4. Secrets bölümünde `API_URL = "https://backend-adresiniz"` tanımlayın.
5. Backend'i ayrı bir hizmette (örneğin Render/Railway) yayınlayın.
