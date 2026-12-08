# Synthetic export examples

Both decks use the same fictional May 2026 shorebird survey brief. They were authored locally for this repository. The native candidate includes an editable PowerPoint table and chart. The mixed candidate uses raster images made from the native candidate's rendered table and chart. Its chart slide keeps native heading text.

| File | Purpose |
| --- | --- |
| [Native candidate](shorebird-native.pptx) | Three slides with native editability indicators, including a table and a chart |
| [Mixed candidate](shorebird-mixed.pptx) | One native, one raster-only, and one mixed slide |
| [Native audit](shorebird-native-audit.json) · [Mixed audit](shorebird-mixed-audit.json) | Expected local audit outputs |
| [Shared brief and reviewer inputs](shorebird-review.json) | Requirements, weights, manually assessed evidence, and references to both audits |
| [Expected comparison](shorebird-comparison.md) | Structural observations, reviewer findings, and synthetic rubric totals |

The brief uses 48 observations across three zones. Both candidate layouts and figures were reviewed after rendering. The weights and scores demonstrate the rubric on these two files. See the [isolated Claude Code results](../tests/README.md).
