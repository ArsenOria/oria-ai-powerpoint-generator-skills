# Runs

| Date | Client | Result |
| --- | --- | --- |
| 2026-12-08 | Claude Code 2.1.316, plugin loaded with `--plugin-dir` | Pass. Claude activated `oria-ai-powerpoint-generator:powerpoint-export-comparison` and ran its bundled Python script against the synthetic `shorebird-review.json` fixture. The raw answer matches [the expected output](expected.md) except for the final newline. [Raw answer](../../examples/real-run-powerpoint-export-comparison.md) |
