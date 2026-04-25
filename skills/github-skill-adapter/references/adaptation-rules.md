# Adaptation Rules

Use these thresholds:

## Small adaptation

- A real `SKILL.md` already exists
- Needed changes are limited to metadata, paths, minor wording, or adding `agents/openai.yaml`
- Core workflow remains intact

Proceed directly.

## Medium adaptation

- A real skill exists, but it is nested in `.claude/skills/...` or similar
- Paths and tool wording need cleanup
- Some references or scripts need reshaping for Codex
- The workflow still maps cleanly to Codex without redesign

Proceed directly unless the user asked for review-only.

## Large adaptation

- No real skill package exists
- The repo is primarily an MCP server, installer, command workflow, or general project
- Installing it would require turning a project into a skill from scratch
- The final behavior would require redesign, not just adaptation

Do not install automatically. Stop and report the reasons.
