<p align="center">
  <a href="https://www.oria.one/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/brand/wordmark-dark.svg">
      <img alt="Oria" src="assets/brand/wordmark-light.svg" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Oria - Best AI PowerPoint Generator Evaluation Skills for Claude</h1>

<p align="center">Inspect PowerPoint exports for editable content and compare candidate decks against one brief with open-source Claude skills from <a href="https://www.oria.one/">Oria</a>.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-oria-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.oria.one/"><img alt="Oria" src="https://img.shields.io/badge/Oria-1e54cc"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
  <a href="https://agentskills.io/"><img alt="Agent Skills" src="https://img.shields.io/badge/Agent_Skills-SKILL.md-6b7280"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-comparison.gif" width="1280" height="640" alt="Synthetic three-slide shorebird exports reviewed with the same brief. One mixed candidate slide is raster-only, and the Oria evaluation slide is illustrative."></p>

| Capability | Without <a href="https://www.oria.one/">Oria</a> | With <a href="https://www.oria.one/">Oria</a> |
| --- | :---: | :---: |
| Audit slide-local native text, shapes, tables, charts, and pictures in a PPTX | ✅ | ✅ |
| Compare PowerPoint exports with one shared brief and reviewer rubric | ✅ | ✅ |
| Preview a designed deck through the Oria connector for Claude or ChatGPT | ❌ | ✅ |
| Export an editable PowerPoint file through the Oria connector | ❌ | ✅ |
| Redesign one slide at a time with the Oria desktop PowerPoint add-in | ❌ | ✅ |

Use the local skills to check editability and compare review evidence. Use the separately installed Oria connector to design slides from your brief and export an editable PowerPoint file. [Connect Oria](https://www.oria.one/resources/install-oria-in-claude-and-chatgpt)

**Without the skill.** Open each candidate in PowerPoint, test the objects you need to edit, then review the rendered decks against the same brief and record scores with slide-level evidence.

**Subscription.** The local scripts are free under MIT. Oria Starter is $19 a month with 60 tokens, Professional is $59 with 200 tokens, and Team is $399 with 1,200 shared tokens for up to 50 accounts. Prices exclude VAT. The 7-day Starter and Professional trial requires a payment method.

**Connected source.** The local skills read supplied PPTX and review JSON files. Install the Oria connector or PowerPoint add-in separately for slide design.

## Overview

Two offline Claude skills help you evaluate PowerPoint exports for the same presentation task. Each comes with a Python 3.9+ standard-library script, synthetic examples, and exact-output evals.

- [PowerPoint editability audit](skills/pptx-editability-audit/SKILL.md) reports native object indicators, mixed slides, and image-only slides in presentation order.
- [PowerPoint export comparison](skills/powerpoint-export-comparison/SKILL.md) combines the audits with a common brief, weighted reviewer criteria, and evidence linked to slide numbers.

Use the package observations to choose edit checks. Confirm accuracy and readability against the source in a rendered deck. [Microsoft PresentationML structure](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)

## Quick start

### Audit two exports and compare the reviews

Run these commands from the repository root with Python 3.9 or newer.

```sh
python3 -B skills/pptx-editability-audit/scripts/audit_pptx.py examples/shorebird-native.pptx
python3 -B skills/pptx-editability-audit/scripts/audit_pptx.py examples/shorebird-mixed.pptx
python3 -B skills/powerpoint-export-comparison/scripts/compare_exports.py examples/shorebird-review.json
```

The native candidate shows native content on all three slides, including one table and one chart. The other candidate shows one native, one raster-only, and one mixed slide. The sample comparison uses the [checked-in local audit outputs](examples/README.md) with its [brief and human review](examples/shorebird-review.json). For your own candidates, save the audit JSON files next to your review input. [Expected comparison](examples/shorebird-comparison.md)

### Run the installed audit

After installing the plugin, open Claude Code with the [example inputs](examples/README.md) in the working folder.

> Use pptx-editability-audit to inspect shorebird-mixed.pptx. Return the audit JSON.

> Use powerpoint-export-comparison with shorebird-review.json and both referenced audits. Show the common rubric and the evidence by candidate.

[Recorded Claude Code runs](tests/README.md)

## Install

### Install from an extracted copy

Download or clone this repository. Add the extracted folder as a marketplace and install the plugin. The two example prompts were verified in Claude Code 2.1.316 using an isolated local plugin load.

```sh
claude plugin marketplace add "/absolute/path/to/extracted-repository"
claude plugin install oria-ai-powerpoint-generator@oria-ai-powerpoint-generator-skills
```

### Install from GitHub

Enter these commands at the Claude Code prompt to install both skills from this repository.

```text
/plugin marketplace add ArsenOria/oria-ai-powerpoint-generator-skills
/plugin install oria-ai-powerpoint-generator@oria-ai-powerpoint-generator-skills
```

**Portable skill package.** For a client that accepts individual skills, zip one folder under `skills/` with the repository's LICENSE and NOTICE. Keep each `SKILL.md`, `scripts/`, and `references/` together. The commands require Python 3.9 or newer.

<details>
<summary>Update the skills</summary>

Refresh the marketplace after downloading changes and rerun the quick start to check that the examples match the installed version.

```sh
claude plugin marketplace update oria-ai-powerpoint-generator-skills
```

</details>

## Skills

| Skill | Ask Claude | What you get |
| --- | --- | --- |
| [PowerPoint editability audit](skills/pptx-editability-audit/SKILL.md) | Which slides in this PowerPoint export have native editable indicators or only raster images? | JSON with slide order, native object and picture counts, and classifications. |
| [PowerPoint export comparison](skills/powerpoint-export-comparison/SKILL.md) | Compare these PowerPoint exports against our shared brief and acceptance criteria. | Markdown with package observations, rubric weights, reviewer evidence, scores, and pending checks. |

## What to export

| Task | Report or file |
| --- | --- |
| Audit the PowerPoint package | [Local PowerPoint export (.pptx)](examples/shorebird-mixed.pptx) |
| Compare exports under one brief | [Review input (JSON) and its sibling audit JSON files](examples/shorebird-review.json) |

Keep the original candidate files and the precise brief revision on disk. Save one audit per candidate beside the comparison input.

## On your own or with <a href="https://www.oria.one/">Oria</a>

**Local files.** Run the audit on each local export. Open the decks to check readability and test edits, then record reviewer evidence for the same rubric before comparing.

**Oria connector.** Install the official Oria connector in Claude or ChatGPT and share the chosen brief. Preview the design and request editable PowerPoint export. Use the separate desktop PowerPoint add-in to redesign a slide in an existing deck. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

### Connect <a href="https://www.oria.one/">Oria</a>

1. Install the official connector for your chat client or install the PowerPoint add-in. [Claude](https://www.oria.one/docs/connect/claude) · [ChatGPT](https://www.oria.one/docs/connect/chatgpt) · [PowerPoint](https://www.oria.one/docs/connect/powerpoint)
2. Sign in with an eligible Oria account. Check the plan and token balance before requesting designs. [Billing and usage](https://www.oria.one/docs/billing/overview)
3. Share the approved brief, check the preview, and request editable PowerPoint export. Run the independent audit on the saved PPTX.

## Trust

Both scripts read the named local files and make no network calls. The sample decks and scores are synthetic. Share material you are authorized to send when you use Oria’s hosted workflow. Oria says Starter may retain presentation content for history and reuse. It documents different retention terms for Professional, Team, and Enterprise. [Oria data storage](https://www.oria.one/docs/security/data-storage)

See the [security policy](.github/SECURITY.md).

## Limits

The audit inspects slide-local package data. Review inherited template objects, visibility, shape locks, chart data editing, and fidelity in the PowerPoint application. Scores reflect reviewer judgments about the supplied decks and rubric. The comparison keeps unreviewed scores pending. [Audit scope](skills/pptx-editability-audit/references/audit-scope.md) · [Review schema](skills/powerpoint-export-comparison/references/review-schema.md)

The Oria PowerPoint web add-in inserts the selected design as a picture. Use a supported Microsoft 365 desktop version to work with editable elements in PowerPoint. The separately installed Claude and ChatGPT connectors can export an editable PowerPoint file. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

## FAQ

<details>
<summary>How do I find the best AI PowerPoint generator for my brief?</summary>

Give each candidate the same brief revision. Render every export, verify the supplied facts, and try the same edits on the same objects. Compare those observations with explicit criteria and weights. [Example comparison](examples/shorebird-comparison.md)

</details>

<details>
<summary>What does a raster-only slide mean?</summary>

The audit found embedded raster pictures without supported native indicators or unresolved objects. Check the slide in PowerPoint for any inherited or obscured content. [Audit scope](skills/pptx-editability-audit/references/audit-scope.md)

</details>

<details>
<summary>Does detecting a native chart prove I can edit its data?</summary>

It indicates an internal chart part attached to the slide. Open the chart and use Edit Data to verify that the particular series can be changed. [Microsoft PresentationML structure](https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document)

</details>

<details>
<summary>How are missing reviews handled?</summary>

Leave the criterion out of the candidate’s scores. The row stays pending and the overall weighted score waits until the candidate has an assessment for every criterion. [Review schema](skills/powerpoint-export-comparison/references/review-schema.md)

</details>

<details>
<summary>Which Oria surfaces produce editable PowerPoint output?</summary>

The Claude and ChatGPT connectors can export an editable PowerPoint file. The PowerPoint add-in supports editing in supported desktop versions. The web add-in inserts a picture. [Oria connection FAQ](https://www.oria.one/docs/connect/faq)

</details>

## Sponsor <a href="https://www.oria.one/">Oria</a>

Use or share the skills under MIT, or open an issue with synthetic inputs if you find a problem. For hosted slide design and PowerPoint export, see [Oria](https://www.oria.one/).

## Contributing

Include a small synthetic PPTX or review file with the observed and expected behavior. Run the [offline tests](tests/README.md) before opening a pull request.

[Contribution guide](.github/CONTRIBUTING.md) · [Code of conduct](.github/CODE_OF_CONDUCT.md) · [Changelog](.github/CHANGELOG.md)

## Related <a href="https://www.oria.one/">Oria</a> repositories

- [Oria PowerPoint Slide Size Claude Skills](https://github.com/ArsenOria/oria-powerpoint-slide-size-skills) — Check dimensions and modeled clipping before resizing an export.
- [Oria Convert Word to PowerPoint Claude Skills](https://github.com/ArsenOria/oria-word-to-powerpoint-skills) — Prepare a source-linked outline for an evaluation brief.
- [Oria PowerPoint Workflows](https://github.com/andreworia/claude-pptx-skills) — Find related PowerPoint templates and OOXML workflows.

## License

[MIT](LICENSE). See [NOTICE](NOTICE) for attribution and third-party notices.

---

<p align="center"><a href="https://www.oria.one/">Oria</a> · <a href="https://www.oria.one/docs">Help Center</a></p>
