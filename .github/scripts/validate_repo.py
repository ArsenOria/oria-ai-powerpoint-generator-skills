"""Repository self-check for Tau / Oria skill repositories.

Run from the repository root:  python3 .github/scripts/validate_repo.py

Checks: plugin manifests, skill frontmatter, local Markdown links in every
tracked .md file, leftover placeholders, CHANGELOG version vs plugin version,
trigger lists, and every eval case under tests/*/evals/cases/ (runs the script
and compares its output with expected.md byte for byte). Standard library only.
"""
import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path.cwd().resolve()
errors = []


def fail(msg):
    errors.append(msg)


def load(path):
    try:
        return json.loads((ROOT / path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        fail(f"{path}: {exc}")
        return {}


def manifests():
    market = load(".claude-plugin/marketplace.json")
    plugin = load(".claude-plugin/plugin.json")
    plugins = market.get("plugins") or [{}]
    if plugins[0].get("name") != plugin.get("name"):
        fail("marketplace.json and plugin.json name differ")
    if plugins[0].get("version") != plugin.get("version"):
        fail("marketplace.json and plugin.json version differ")
    changelog = (ROOT / ".github/CHANGELOG.md").read_text(encoding="utf-8") if (ROOT / ".github/CHANGELOG.md").is_file() else ""
    if plugin.get("version") and f"## {plugin['version']} " not in changelog:
        fail(f"CHANGELOG has no entry for version {plugin.get('version')}")


def skills():
    found = sorted((ROOT / "skills").glob("*/SKILL.md"))
    if not found:
        fail("no skills/<name>/SKILL.md")
    for f in found:
        text = f.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n", text, re.S)
        if not m:
            fail(f"{f.relative_to(ROOT)}: missing frontmatter")
            continue
        meta = dict(re.findall(r"^(\w+):\s*(.+)$", m.group(1), re.M))
        if meta.get("name") != f.parent.name:
            fail(f"{f.relative_to(ROOT)}: name '{meta.get('name')}' != folder '{f.parent.name}'")
        if len(meta.get("description", "")) < 60:
            fail(f"{f.relative_to(ROOT)}: description too short to trigger reliably")
        if "../../" in text:
            fail(f"{f.relative_to(ROOT)}: links outside the skill folder break a portable install")
        trig = ROOT / "tests" / f.parent.name / "evals" / "triggers.json"
        if not trig.is_file():
            fail(f"missing {trig.relative_to(ROOT)}")
        else:
            t = json.loads(trig.read_text(encoding="utf-8"))
            if len(t.get("should_trigger", [])) < 3 or len(t.get("should_not_trigger", [])) < 3:
                fail(f"{trig.relative_to(ROOT)}: need 3+ should_trigger and should_not_trigger prompts")


def links():
    for md in ROOT.rglob("*.md"):
        if ".git" in md.parts:
            continue
        text = re.sub(r"^\s*(```+|~~~+).*?^\s*\1\s*$", "", md.read_text(encoding="utf-8"), flags=re.M | re.S)
        if re.search(r"\{\{[A-Z_]+\}\}|<YOUR[_ ]|\bTODO\b", text):
            fail(f"{md.relative_to(ROOT)}: placeholder left")
        targets = re.findall(r"\]\(<?([^\s)>]+)>?\)", text) + re.findall(r"\b(?:href|src|srcset)=\"([^\"]+)\"", text)
        for raw in targets:
            u = urlsplit(raw)
            if u.scheme or u.netloc or not u.path:
                continue
            target = (md.parent / unquote(u.path)).resolve()
            if not target.exists():
                fail(f"{md.relative_to(ROOT)}: broken link {raw}")


def cases():
    for case in sorted(ROOT.glob("tests/*/evals/cases/*/case.json")):
        spec = json.loads(case.read_text(encoding="utf-8"))
        cmd = [sys.executable, "-B", str(ROOT / spec["script"]), *spec["args"]]
        run = subprocess.run(cmd, cwd=case.parent, capture_output=True, text=True)
        expected = (case.parent / spec["expected"]).read_text(encoding="utf-8")
        if run.returncode != 0 or run.stdout != expected:
            fail(f"{case.parent.relative_to(ROOT)}: output differs from {spec['expected']} (rc={run.returncode})")


def main():
    manifests()
    skills()
    links()
    cases()
    if errors:
        print("FAIL")
        for e in errors:
            print(" -", e)
        return 1
    n = len(list(ROOT.glob("tests/*/evals/cases/*/case.json")))
    print(f"PASS: manifests, skills, links, placeholders, changelog, {n} eval cases")
    return 0


if __name__ == "__main__":
    sys.exit(main())
