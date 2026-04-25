#!/usr/bin/env python3
from __future__ import annotations

import importlib.util
import os
import re
import sys
from pathlib import Path


def fail(message: str) -> None:
    print(f"[FAIL] {message}", file=sys.stderr)
    raise SystemExit(1)


def parse_frontmatter(skill_md: Path) -> tuple[str, str]:
    text = skill_md.read_text(encoding="utf-8")
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        fail(f"frontmatter missing: {skill_md}")
    frontmatter = match.group(1)

    name_match = re.search(r"^name:\s*(.+)$", frontmatter, re.M)
    if not name_match:
        fail(f"name missing in frontmatter: {skill_md}")
    name = name_match.group(1).strip().strip("\"'")

    desc_match = re.search(r"^description:\s*(.+)$", frontmatter, re.M)
    if desc_match:
        description = desc_match.group(1).strip().strip("\"'")
    else:
        block_match = re.search(r"^description:\s*\|\n((?:[ \t].*\n?)*)", frontmatter, re.M)
        if not block_match:
            fail(f"description missing in frontmatter: {skill_md}")
        description = "\n".join(
            line.strip() for line in block_match.group(1).splitlines() if line.strip()
        )
    if not description:
        fail(f"description empty in frontmatter: {skill_md}")
    return name, description


def parse_openai_yaml(openai_yaml: Path) -> None:
    text = openai_yaml.read_text(encoding="utf-8")
    required_patterns = [
        r"^interface:\s*$",
        r"^\s{2}display_name:\s*.+$",
        r"^\s{2}short_description:\s*.+$",
        r"^\s{2}default_prompt:\s*.+$",
    ]
    for pattern in required_patterns:
        if not re.search(pattern, text, re.M):
            fail(f"missing required interface field in {openai_yaml}")


def check_markdown_links(skill_root: Path) -> None:
    link_pattern = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    for path in skill_root.rglob("*.md"):
        text = path.read_text(encoding="utf-8")
        for link in link_pattern.findall(text):
            if link.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = (path.parent / link).resolve()
            if not target.exists():
                fail(f"broken relative link in {path}: {link}")


def compile_and_import_python(skill_root: Path) -> None:
    for path in skill_root.rglob("*.py"):
        source = path.read_text(encoding="utf-8")
        compile(source, str(path), "exec")
        spec = importlib.util.spec_from_file_location(path.stem, path)
        if spec is None or spec.loader is None:
            fail(f"cannot build import spec for {path}")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)


def main() -> None:
    if len(sys.argv) != 2:
        print("Usage: validate_installed_skill.py <skill-path>", file=sys.stderr)
        raise SystemExit(2)

    skill_root = Path(sys.argv[1]).resolve()
    if not skill_root.is_dir():
        fail(f"skill path not found: {skill_root}")

    skill_md = skill_root / "SKILL.md"
    if not skill_md.is_file():
        fail(f"SKILL.md not found: {skill_md}")

    name, _description = parse_frontmatter(skill_md)
    print(f"[OK] frontmatter: {name}")

    openai_yaml = skill_root / "agents" / "openai.yaml"
    if openai_yaml.exists():
        parse_openai_yaml(openai_yaml)
        print("[OK] agents/openai.yaml")
    else:
        print("[WARN] agents/openai.yaml missing")

    check_markdown_links(skill_root)
    print("[OK] markdown links")

    if any(skill_root.rglob("*.py")):
        compile_and_import_python(skill_root)
        print("[OK] python scripts")
    else:
        print("[OK] no python scripts to validate")


if __name__ == "__main__":
    main()
