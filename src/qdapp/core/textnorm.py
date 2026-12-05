import re
import unicodedata

_BREAKS = re.compile(r"\r\n|[\r\x0b\x0c\u2028\u2029]")
_DROP = re.compile(r"[\x00-\x08\x0e-\x1f\x7f-\x9f\ufdd0-\ufdef\ufffe\uffff]")
_SURROGATE = re.compile(r"[\ud800-\udfff]")

def normalize_text(text: str) -> str:
    """Normalize text once at import; preserve tab and LF."""
    text = _BREAKS.sub("\n", text)
    text = _DROP.sub("", text)
    text = _SURROGATE.sub("\ufffd", text)
    return unicodedata.normalize("NFC", text)

def normalize_metadata(text: str | None) -> str:
    return normalize_text(text or "").strip()
