from pathlib import Path


def test_non_ui_layers_do_not_import_pyside6():
    root = Path(__file__).parents[2] / "src" / "qdapp"
    for layer in ("core", "db", "services"):
        for source in (root / layer).rglob("*.py"):
            text = source.read_text(encoding="utf-8")
            assert "PySide6" not in text, f"PySide6 import/reference found in {source}"
