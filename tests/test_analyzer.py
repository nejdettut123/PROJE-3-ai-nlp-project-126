from backend.model.analyzer import TextAnalyzer


def test_positive_text():
    result = TextAnalyzer().analyze("Bu proje harika ve mükemmel, teşekkürler!")
    assert result["sentiment"] == "positive"
    assert result["word_count"] >= 3


def test_negative_text():
    result = TextAnalyzer().analyze("Bu kötü bir hata ve başarısız bir sonuç.")
    assert result["sentiment"] == "negative"


def test_empty_text():
    try:
        TextAnalyzer().analyze("   ")
        assert False, "Boş metin kabul edilmemelidir"
    except ValueError:
        assert True
