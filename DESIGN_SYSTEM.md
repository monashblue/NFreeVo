# NFreeVo Design System — v1

## Brand
- Product: NFreeVo
- Descriptor: Qualitative Data Analysis Software
- Tagline: Explore • Analyze • Discover
- Character: professional, modern, academic, clean, sophisticated

## Color tokens
| Token | Light | Dark |
|---|---|---|
| Background | `#F4F6FF` | `#151A31` |
| Surface | `#FFFFFF` | `#202744` |
| Text | `#1B1F3B` | `#F4F6FF` |
| Muted | `#5B6780` | `#B6C1DC` |
| Accent | `#168BFA` | `#46C6F5` |
| Border | `#DCE4F2` | `#3B4668` |
| Stack | `#EAF0FA` | `#1B223D` |
| Accent fill (with `on_accent` text) | `#0A6CD0` / `#FFFFFF` | `#46C6F5` / `#10162B` |
| Accent text | `#0B63BE` | `#46C6F5` |
| Border strong (inputs, buttons, scrollbars) | `#8190AE` | `#6F7EA6` |

`Accent` (`#168BFA` / `#46C6F5`) is for focus and hover borders only. White on `#168BFA` measures 3.44:1 and white on `#46C6F5` 1.97:1, so any fill or text that carries words uses the fill and text tokens above. `tests/unit/test_theme.py` checks every pair against WCAG AA (4.5:1 text, 3:1 control edges).

Brand palette also reserves Indigo `#3738B8` and Violet `#A58AF5` for selective emphasis.
Do not use gradients as a default surface treatment.

## Typography and geometry
- UI: Segoe UI, 10 pt baseline.
- Reading surface: preserve Source Serif 4 and its existing zoom behavior.
- Spacing base: 4 px (`SPACE` tokens).
- Radius: 6 / 9 / 12 px (`RADIUS` tokens).
- Use solid surfaces for work areas; reserve translucent/glass treatment for occasional accents.

## Layout
- Header is plain chrome (logo, name, tagline, project chip, theme button). The three work areas are cards: Dokumen/Kode sidebar, reader, inspector.
- Lists inside a card are inset regions (`stack` fill, no border). Dividers separate the reader header, text and coding bar.
- Tabs use an underline marker, not a second frame inside the inspector card.
- Code colors appear as a swatch next to the code name. Text color is never tinted by code color.
- Empty lists show a message with the cause and the next action (`HintListWidget`, `HintTreeWidget`).

## Reusable widgets
- `Panel`: neutral content surface.
- `SectionLabel`: section heading.
- `PrimaryButton`: emphasized action.
- `compact(button)`: smaller padding for buttons in a section header.
- `card(name)`, `Divider`, `ElidedLabel`, `color_swatch`, `HintListWidget`, `HintTreeWidget`.
- Other actions use standard `QPushButton`.

## Compatibility
`LIGHT`, `DARK`, `CODE_COLORS`, `DARK_CODE`, and `stylesheet(theme)` remain available so current imports and theme switching continue to work.
No database, service, importer, exporter, reader-selection, or coding logic is changed in this phase.
