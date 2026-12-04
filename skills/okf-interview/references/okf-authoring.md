# OKF authoring contract

Based on [OKF v0.3 SPEC.md](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/SPEC.md). The bundled validator is copied unchanged from `skills/okf-generate/scripts/validate.py` at that revision, copyright 2026 Google LLC, Apache-2.0. The license is [OKF-LICENSE.txt](OKF-LICENSE.txt). It requires Python 3.9+ and PyYAML. No upstream skill installation or model API is needed. This reference summarizes the subset needed for interviews; consult the pinned specification for advanced fields or migrations.

## Structure and identity

- A bundle is a directory tree. Concepts are UTF-8 `.md` files with YAML frontmatter and a nonempty string `type`. `type` is the only universally required concept field. Type names are extensible; reuse existing local conventions.
- Use stable lowercase filenames. The concept ID is its bundle-relative path without `.md`.
- Reserve `index.md` for navigation and `log.md` for history; they are not concepts.
- Root `index.md`: frontmatter with `okf_version: "0.3"`, a title, a one-sentence `description` written for routing (what the bundle covers and when to use it, so an agent with several bundles can choose without reading them), and a license only if known. Preserve existing root metadata when regenerating the index.
- Directory indexes: no frontmatter; one or more `#` headings, each followed by entries in the form `* [Title](file.md) - description`, copying the concept's `description`. This skill groups area-index headings by consequence, most serious first. `log.md`: no frontmatter; newest `## YYYY-MM-DD` entries first.
- A concept's frontmatter starts and ends with a line exactly `---`. Use a YAML mapping, no duplicate keys or custom tags. Body text is Markdown with GFM tables and footnotes.

## Minimal interview-derived concept

A template, not a factual example. Replace placeholders with supported facts, omit fields you cannot justify, and never write the placeholder timestamp literally. `new_concept.py` writes this for you.

```yaml
---
type: Gotcha
title: <The rule itself, e.g. "Never replay a submission whose outcome is unknown">
description: <When to read it, e.g. "Read before changing retry or timeout handling in the invoice client.">
tags: [<area>]
x-okf-interview-anchors: [src/invoices/client.py#submit]
sources:
  - id: engineer
    resource: "Interview with the invoice-integration maintainer about submission handling on 2026-11-22; no recording retained"
    title: "Engineer interview"
  - id: code
    resource: "https://github.com/<org>/<repo>/blob/<commit>/src/invoices/client.py"
    title: "client.py at <commit>"
generated:
  by: "<agent>/<model>"
  at: "<actual current RFC3339 timestamp with offset>"
status: draft
---
```

The body leads with the rule, then **Why:**, **Applies to:**, and when relevant **Instead / how to check:** and **Unknown:** (see SKILL.md). Cite an interview claim as `...[^engineer]`, with `[^engineer]: Engineer interview` at the end; footnote labels match `sources[].id`. Use a separate source id for code, git history or documents. Only cite a code source when the concept states something taken from it (an anchor value, a commit); a path in **Applies to:** needs no citation. Do not cite an interview as proof that a suspected technical cause is established.

`x-okf-interview-anchors` is this skill's extension key (OKF reserves the `x-` prefix for producers): a list of repository-relative `path` or `path#symbol` strings that the concept is about. `check_anchors.py` uses it to flag concepts whose code has moved or changed since `generated.at`.

## Provenance and links

Each `sources` entry requires `resource`. It can identify an accessible artifact or describe a source scope such as “Engineering interview about the billing integration on <date>; no recording retained.” Do not fabricate a URL, transcript path, or personal actor. A `source` document in the bundle can hold consented, curated interview evidence; it need not contain raw replies. Raw notes should normally remain outside the consumable bundle.

Use pinned commit URLs for repository evidence. `resource` on the concept itself is optional; set it only for a genuine canonical asset, not an invented API or issue URL.

Use relative Markdown links between concepts, such as `../decisions/replay.md`. Write frontmatter path fields (`resource`, `sources[].resource`, `superseded_by` and similar) with a leading `/` from the bundle root, such as `/references/interview.md`; a path without one resolves from the directory of its own file, and a value with a scheme such as `https:` is an absolute URL. Link only to existing files. Keep repository links external so a bundle stays portable. Source footnotes attribute claims, while ordinary links connect related knowledge.

## Trust, lifecycle, and extensions

`generated.by` records the real producer, in `<product>/<model-or-version>` or `<scheme>:<id>` form. `generated.at` is the actual last meaningful change time: take it from `date -u +%Y-%m-%dT%H:%M:%SZ` (or let `new_concept.py` set it), never type or round it; `check_content.py` rejects a time in the future. Do not guess a model identifier you do not know; use a truthful actor such as `process:okf-interview-author` and explain it if necessary.

`verified` records actual confirmation of the finished content with `by` and `at`. No current event means unverified; a current non-human event means machine-confirmed; a current `human:<id>` event means human-reviewed. Structural validation is not content verification. A simulated engineer is never a human reviewer. Preserve old events. Only current verifications count: one is current when its `at` is equal to or later than `generated.at`, so a change in meaning makes earlier reviews history and the tier drops until a person confirms again.

`status` is `draft`, `stable`, or `deprecated`; omitted means `stable`. OKF defines `draft` as "not yet reviewed, possibly incomplete", so mark interview output `draft` until a named person has reviewed it. A draft may carry a stated gap in an `Unknown:` line; it must not carry a guess presented as fact or a half-procedure that would make an agent act wrongly. Do not use `status: unknown` or `status: resolved`. Use `deprecated` and `superseded_by` for retirement and replacement.

Set `stale_after` only for a real agreed review/expiry date. Preserve unknown keys. Additional metadata should use `x-<producer>-<name>`, for example `x-okf-interview-synthetic: true`; label synthetic content visibly in its body too. Do not add custom trust scores or risk scores as if they were standard fields.

## Actors, migration and retirement

Actors are `<producer>/<version>` for tools and `<scheme>:<id>` for everything else, with the schemes `human:`, `team:` and `process:`. Only `human:` earns the human-reviewed tier, because a team name does not say which person checked the content; never record `team:` as a review of this skill's output.

For migrating a v0.1 or v0.2 bundle, and for the full rules on `status: deprecated`, `superseded_by` and moving or renaming a concept (leave a short deprecated concept at the old path), use the upstream skill's references rather than copies kept here: [migration](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-generate/references/migration.md) and [`okf-generate` rules 9 and 10](https://github.com/open-knowledge-format/open-knowledge-format/blob/527e81aff55992be21507e97004286789126f88c/skills/okf-generate/SKILL.md).
