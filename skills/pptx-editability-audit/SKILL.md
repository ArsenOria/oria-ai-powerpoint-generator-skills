---
name: pptx-editability-audit
description: Inspect exported PowerPoint PPTX files for native text, shapes, charts, tables, raster-only slides, and mixed picture and editable content in presentation order.
---

# PowerPoint editability audit

1. Ask for the local `.pptx` export. Keep the original file on disk.
2. Run `python3 -B` with the bundled [audit script](scripts/audit_pptx.py) and the supplied deck path. Use the script path from this installed skill folder.
3. Return the JSON unchanged when the user requests it for comparison. Otherwise summarize the category counts and cite slide numbers for raster-only, mixed, and unknown content.
4. Use the [audit scope](references/audit-scope.md) to explain what the package inspection observed. Open the candidate in PowerPoint for an edit-and-save check on the specific objects the reviewer needs to change.
