---
name: github-skill-adapter
description: Use this skill when the user provides a GitHub repository URL and wants Codex to inspect a third-party skill, decide whether it fits Codex, adapt it if needed, install it into the appropriate `~/.codex/skills` bucket, and validate it with both static checks and a minimal real test that matches the skill's core capability.
---

# GitHub Skill Adapter

## Overview

This skill standardizes the workflow for bringing third-party GitHub skills into Codex. It handles inspection, fit assessment, Codex-specific adaptation, installation, validation, and a concise final report.

The goal is not only to copy files. The goal is to decide whether the target repository should be installed at all, and if installed, prove that the adapted skill actually works.

## When to use

Use this skill when the user asks to:

- inspect a GitHub skill repository for Codex compatibility
- install a third-party skill from GitHub into `~/.codex/skills`
- adapt a Claude Code skill or `.claude/skills/...` package for Codex
- evaluate whether a repo is a real skill, an MCP project, a command workflow, or something that should not be installed directly
- add one or more new skills under a suitable secondary bucket such as `office-tools`, `quant`, `finance`, `academic-writing`, or another clearly justified category

Do not use this skill for ordinary application repositories unless the user explicitly wants to extract or package a skill from them.

## Workflow

### Step 1: Inspect the local skill landscape

Before touching the target repo:

1. List the existing secondary buckets under `~/.codex/skills`.
2. Check whether a suitable bucket already exists.
3. Prefer reusing an existing bucket. Create a new secondary bucket only when the fit is genuinely poor.

If the user gave a clear placement preference, follow it unless it conflicts with the repository's actual purpose.

Read [references/placement-rules.md](references/placement-rules.md) when the right bucket is unclear.

### Step 2: Clone to a temporary inspection directory

Clone the target GitHub repository into `/tmp/<repo>-inspect`.

Do not install directly from the remote repository into `~/.codex/skills`.

Inspect the real layout, not just the README:

- root-level `SKILL.md`
- `skills/<name>/SKILL.md`
- `.claude/skills/<name>/SKILL.md`
- `agents/openai.yaml`
- `references/`
- `scripts/`

If the repo has no real `SKILL.md`, treat it as not directly installable and explain why.

### Step 3: Decide whether the repo should be installed

Classify the target into one of these buckets:

- **Direct skill**: already structured as a real skill and close to Codex-ready
- **Adaptable skill**: a real skill exists, but it needs Codex-specific cleanup
- **Workflow project**: command-style repo or multi-file helper project that might be convertible, but is not a direct install
- **Not a skill**: plugin, MCP server, installer, or general repo without a real skill package

Use [references/adaptation-rules.md](references/adaptation-rules.md) to decide whether the change size is small, medium, or large.

Decision rule:

- Small or medium adaptation: proceed
- Large adaptation: stop and report the reasons unless the user explicitly wants that rewrite

### Step 4: Install only the necessary skill content

Copy only what belongs to the final skill package:

- `SKILL.md`
- `agents/openai.yaml` if present
- `references/`
- `scripts/`
- required assets only when they are part of the skill's real operation

If the destination skill directory already exists:

- inspect the existing installed copy first
- if the user clearly wants an update, update in place
- if updating would overwrite unknown local customization, stop and report that conflict
- do not silently destroy a user-modified skill

Do not carry over repository-level clutter such as:

- README files used only for human repo documentation
- install or uninstall scripts
- marketplace files
- unrelated multi-agent templates
- repo-level screenshots or social assets

### Step 5: Perform Codex-specific adaptation

Adjust the installed skill so that it fits Codex cleanly.

Typical changes:

- keep frontmatter stable and focused on `name` and `description`
- remove non-standard fields such as `argument-hint`, `user-invokable`, `allowed-tools`, or similar Claude-specific metadata when they are not needed
- replace `.claude/...` and `~/.claude/...` paths with skill-relative or `~/.codex/...` paths
- replace Claude-specific tool wording such as `AskUserQuestion`, `Write tool`, `Read tool`, or slash-command-centric language with neutral Codex-compatible wording
- create `agents/openai.yaml` when it is missing
- keep the original workflow intact unless it directly conflicts with Codex use

Do not rename the skill unless there is a concrete compatibility or clarity reason.

### Step 6: Run static validation

After installation, run the static validation script:

```bash
python3 scripts/validate_installed_skill.py <installed-skill-path>
```

The validation must cover:

- `SKILL.md` frontmatter presence and required fields
- `agents/openai.yaml` structure and required interface fields
- relative markdown links inside the skill package
- Python script compilation and import-level checks for `scripts/*.py`

If static validation fails, fix the skill before moving on.

### Step 7: Run one minimal real test

Static validation is necessary but not sufficient.

You must choose **one minimal real test** that is closest to the target skill's core capability. Use judgment. Do not over-design this.

Examples:

- for a file-generation skill, generate the smallest real artifact
- for a browser automation skill, complete one minimal browser-side action
- for a parsing skill, parse one real page or file
- for a download skill, trigger one real download path
- for a document skill, read or write one minimal document

The test must be:

- real, not hypothetical
- as small as possible
- representative of the skill's main value

If a real test cannot be run because of environment, credentials, permissions, or external service gating, report that explicitly and do not pretend the installation is complete.

Read [references/testing-rules.md](references/testing-rules.md) when choosing the test.

### Step 8: Report the result

Report only the important facts:

- whether the repository was installable
- where the skill was installed
- what was adapted
- what static validation passed
- what minimal real test was chosen
- whether that test passed or what blocked it
- whether Codex restart is required

## Required behavior

- Prefer the real repository structure over the README's claims.
- Install into the narrowest reasonable secondary bucket.
- Keep adaptation conservative. Preserve the upstream workflow where possible.
- Stop early on large rewrites unless the user explicitly wants them.
- Never call installation complete without at least one minimal real test or an explicit blocker.

## Resources

- [references/placement-rules.md](references/placement-rules.md)
- [references/adaptation-rules.md](references/adaptation-rules.md)
- [references/testing-rules.md](references/testing-rules.md)
- [references/report-template.md](references/report-template.md)
- `scripts/validate_installed_skill.py`

## Example prompts

- `Use $github-skill-adapter to inspect this GitHub skill repo, adapt it for Codex if appropriate, install it, and validate it.`
- `Use $github-skill-adapter to evaluate whether this repo is a real skill or an MCP/tool project, and only install it if the adaptation is small or medium.`
- `Use $github-skill-adapter to add this third-party skill to the right ~/.codex/skills bucket and verify it with one minimal real test.`
