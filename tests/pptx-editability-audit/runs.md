# Runs

| Date | Client | Result |
| --- | --- | --- |
| 2026-12-08 | Claude Code 2.1.316, plugin loaded with `--plugin-dir` | Pass. Claude activated `oria-ai-powerpoint-generator:pptx-editability-audit` and ran its bundled Python script against the synthetic `shorebird-mixed.pptx` fixture. The raw answer matches [the expected output](expected.md) except for the final newline. [Raw answer](../../examples/real-run-pptx-editability-audit.md) |
