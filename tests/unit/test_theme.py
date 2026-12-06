from qdapp.ui.theme import DARK, LIGHT, PALETTE, RADIUS, SPACE, stylesheet, theme_copy


def test_brand_tokens_and_legacy_theme_keys():
    assert PALETTE["blue"] == "#168BFA"
    assert PALETTE["indigo"] == "#3738B8"
    assert PALETTE["violet"] == "#A58AF5"
    assert {"bg", "surface", "text", "muted", "accent", "border", "stack"} <= LIGHT.keys()
    assert {"bg", "surface", "text", "muted", "accent", "border", "stack"} <= DARK.keys()


def test_theme_stylesheet_and_scale_tokens():
    css = stylesheet(LIGHT)
    assert "QPushButton" in css and "nfreevoPanel" in css
    assert SPACE["sm"] == 8 and RADIUS["md"] == 9


def test_theme_copy_is_independent():
    theme = theme_copy("light")
    theme["bg"] = "#000000"
    assert LIGHT["bg"] != theme["bg"]


def _luminance(hex_color):
    channels = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def _contrast(a, b):
    hi, lo = sorted((_luminance(a), _luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def test_text_pairs_meet_wcag_aa_in_both_themes():
    from qdapp.ui.theme import READER_INK
    for name, t in (("light", LIGHT), ("dark", DARK)):
        pairs = [
            ("text/bg", t["text"], t["bg"]),
            ("text/surface", t["text"], t["surface"]),
            ("muted/bg", t["muted"], t["bg"]),
            ("muted/surface", t["muted"], t["surface"]),
            ("muted/stack", t["muted"], t["stack"]),
            ("on_accent/accent_fill", t["on_accent"], t["accent_fill"]),
            ("on_accent/accent_fill_hover", t["on_accent"], t["accent_fill_hover"]),
            ("accent_text/surface", t["accent_text"], t["surface"]),
            ("accent_text/stack", t["accent_text"], t["stack"]),
            ("text/accent_soft", t["text"], t["accent_soft"]),
        ]
        for label, fg, bg in pairs:
            assert _contrast(fg, bg) >= 4.5, f"{name} {label}: {_contrast(fg, bg):.2f}"
        # Edges of inputs and buttons need 3:1 against the surface they sit on.
        assert _contrast(t["border_strong"], t["surface"]) >= 3.0, name


def test_reader_text_is_readable_on_every_highlight():
    from qdapp.ui.theme import CODE_COLORS, READER_INK
    for _, light_bg, dark_bg in CODE_COLORS:
        assert _contrast(READER_INK["light"], light_bg) >= 4.5, light_bg
        assert _contrast(READER_INK["dark"], dark_bg) >= 4.5, dark_bg
