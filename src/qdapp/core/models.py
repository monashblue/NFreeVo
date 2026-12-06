from dataclasses import dataclass

@dataclass(frozen=True)
class TextRange:
    start: int
    end: int

    def validate(self, text_length: int) -> None:
        if self.start < 0 or self.end <= self.start or self.end > text_length:
            raise ValueError("Rentang teks tidak valid.")
