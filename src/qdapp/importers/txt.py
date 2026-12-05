from __future__ import annotations

from pathlib import Path
from qdapp.core.textnorm import normalize_text


def read_txt(path: str, encoding_fallback: str | None = None) -> str:
    raw = Path(path).read_bytes()
    # UTF-16 BOM must be checked before UTF-8 and legacy single-byte encodings.
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        text = raw.decode("utf-16")
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            if encoding_fallback is None:
                raise UnicodeDecodeError(
                    "utf-8", raw, 0, max(1, min(1, len(raw))),
                    "File bukan UTF-8; pengguna dapat memilih Windows-1252",
                )
            if encoding_fallback.lower().replace("_", "-") not in {"cp1252", "windows-1252"}:
                raise ValueError("Encoding fallback yang didukung hanya Windows-1252.")
            text = raw.decode("cp1252")
    return normalize_text(text)
