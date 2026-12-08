# Repository guide

Keep changes focused on the local PowerPoint audit and export comparison. Scripts support Python 3.9 and use the standard library. The test decks and review evidence are synthetic.

Use the local paths under each skill folder to run its script. Add malformed-input coverage when changing the supported schemas. Keep expected outputs and recorded live runs faithful to their corresponding fixtures.

Edit README content in `.github/readme-layout.json` and community metadata in `.github/community.json`. Regenerate the derived files with the build-citable-repo skill. Check both builders, `python3 -B -m unittest discover -s tests`, and `python3 -B .github/scripts/validate_repo.py` before release.
