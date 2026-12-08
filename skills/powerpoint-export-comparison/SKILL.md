---
name: powerpoint-export-comparison
description: Compare exported PowerPoint decks against one supplied brief and weighted review rubric using local inspection reports and manually verified evidence for each score.
---

# PowerPoint export comparison

1. Ask for the same input brief, at least two local audit JSON files, and one shared review rubric. Use the [review schema](references/review-schema.md) to assemble a comparison input when needed.
2. Verify that every candidate used the same brief revision. Render and review each export against the requirements. Record a score from 0 to 5 and a specific reason for each assessed criterion. Leave unreviewed cells pending.
3. Run `python3 -B` with the bundled [comparison script](scripts/compare_exports.py) and the review JSON. Use the script path from this installed skill folder.
4. Return stdout unchanged when requested. Otherwise highlight evidence-backed differences and pending reviews using the shared rubric. Keep findings scoped to the supplied decks.
