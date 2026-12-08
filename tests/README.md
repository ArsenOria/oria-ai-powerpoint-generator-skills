# Verification

Run the standard-library tests and the repository validator from the repository root.

```sh
python3 -B -m unittest discover -s tests -v
python3 -B .github/scripts/validate_repo.py
```

The exact-output evals cover native and mixed PPTX exports, a completed comparison, and a pending score. Each skill also has a recorded isolated Claude Code run.

- [PowerPoint editability audit](pptx-editability-audit/runs.md)
- [PowerPoint export comparison](powerpoint-export-comparison/runs.md)
