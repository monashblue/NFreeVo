from qdapp.core.textnorm import normalize_text

def test_normalization():
    assert normalize_text("A\r\nB\u2028C\x0bD") == "A\nB\nC\nD"

def test_surrogate_replaced_and_nfc():
    assert normalize_text("e\u0301\ud800") == "é\ufffd"
