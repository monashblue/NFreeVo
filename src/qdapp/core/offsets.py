from bisect import bisect_left

class OffsetMap:
    """Translate Python Unicode code-point offsets and Qt UTF-16 offsets."""
    def __init__(self, text: str):
        self._length = len(text)
        self._wide = [i for i, ch in enumerate(text) if ord(ch) > 0xFFFF]
        self._wide_u16 = [i + n for n, i in enumerate(self._wide)]

    def to_qt(self, cp: int) -> int:
        if not 0 <= cp <= self._length:
            raise ValueError("Code-point offset di luar batas teks.")
        return cp + bisect_left(self._wide, cp)

    def from_qt(self, u16: int) -> int:
        max_u16 = self._length + len(self._wide)
        if not 0 <= u16 <= max_u16:
            raise ValueError("UTF-16 offset di luar batas teks.")
        # A cursor position inside a surrogate pair maps to the code point
        # containing that pair; normal Qt cursor boundaries avoid this case.
        return u16 - bisect_left(self._wide_u16, u16)
