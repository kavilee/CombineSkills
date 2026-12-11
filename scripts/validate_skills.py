#!/usr/bin/env python3
"""Validate CombineSkills directory structure, frontmatter, uniqueness, and links."""

from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
PACKS_DIR = ROOT / "packs"

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str] | tuple[None, str]:
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    fm: dict[str, str] = {}
    cur_key: str | None = None
    cur_val: list[str] = []
    for line in parts[1].splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if m and not line.startswith((" ", "\t")):
            if cur_key is not None:
                fm[cur_key] = " ".join(cur_val).strip()
            cur_key = m.group(1)
            val = m.group(2).strip()
            if val in (">-", ">", "|", "|-"):
                cur_val = []
            else:
                cur_val = [val.strip("'\"")]
        elif cur_key is not None and line.startswith((" ", "\t")):
            cur_val.append(line.strip())
    if cur_key is not None:
        fm[cur_key] = " ".join(cur_val).strip()
    return fm, parts[2]


def check_relative_links(skill_dir: Path, body: str) -> list[str]:
    """Verify relative links inside a SKILL.md (ignoring fenced code blocks)."""
    broken: list[str] = []
    in_fence = False
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        for match in LINK_RE.finditer(line):
            raw = match.group(1).strip()
            if not raw or raw.startswith(("#", "http://", "https://", "mailto:", "file://", "data:")):
                continue
            target_part = raw.split("#", 1)[0].split("?", 1)[0].strip()
            if not target_part:
                continue
            resolved = (skill_dir / target_part).resolve()
            try:
                resolved.relative_to(skill_dir.resolve())
            except ValueError:
                # Allow links inside repo root if intentional, otherwise check existence
                pass
            if not resolved.exists():
                broken.append(raw)
    return broken


def validate_collection(container: Path, label: str, seen_names: dict[str, list[str]], check_links: bool) -> tuple[int, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    count = 0

    if not container.exists():
        errors.append(f"Missing directory: {container}")
        return 0, errors, warnings

    for child in sorted(container.iterdir()):
        if child.name.startswith("."):
            continue
        if not child.is_dir():
            errors.append(f"[{label}] Unexpected file at skill level (must be <skill>/SKILL.md): {child.relative_to(ROOT)}")
            continue

        count += 1
        rel = child.relative_to(ROOT).as_posix()
        seen_names[child.name].append(rel)

        skill_md = child / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"[{rel}] Missing SKILL.md")
            continue

        text = skill_md.read_text(encoding="utf-8", errors="replace")
        fm, body = parse_frontmatter(text)
        if fm is None:
            errors.append(f"[{rel}] Missing or invalid YAML frontmatter")
            continue

        name = fm.get("name", "").strip()
        desc = fm.get("description", "").strip()

        if not name:
            errors.append(f"[{rel}] Frontmatter missing 'name'")
        elif name != child.name:
            errors.append(f"[{rel}] Frontmatter name '{name}' != directory name '{child.name}'")
        elif not NAME_RE.match(name):
            warnings.append(f"[{rel}] Name '{name}' is not lowercase hyphenated")

        if not desc:
            errors.append(f"[{rel}] Frontmatter missing 'description'")

        if check_links:
            broken = check_relative_links(child, body)
            for b in broken:
                errors.append(f"[{rel}] Broken relative link: {b}")

    return count, errors, warnings


def main() -> None:
    seen_names: dict[str, list[str]] = defaultdict(list)
    all_errors: list[str] = []
    all_warnings: list[str] = []

    core_count, errs, warns = validate_collection(SKILLS_DIR, "core", seen_names, check_links=True)
    all_errors.extend(errs)
    all_warnings.extend(warns)

    pack_counts: dict[str, int] = {}
    if PACKS_DIR.exists():
        for pack in sorted(PACKS_DIR.iterdir()):
            if pack.name.startswith(".") or not pack.is_dir():
                continue
            p_count, errs, warns = validate_collection(pack, f"pack:{pack.name}", seen_names, check_links=False)
            pack_counts[pack.name] = p_count
            all_errors.extend(errs)
            all_warnings.extend(warns)
            # Also check links on merged pack skills
            for merged_pack_skill in ("react-native-dev", "vercel-deploy", "cloudflare-deploy", "openai-docs"):
                ms = pack / merged_pack_skill
                if ms.is_dir() and (ms / "SKILL.md").is_file():
                    _, body = parse_frontmatter((ms / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
                    for b in check_relative_links(ms, body):
                        all_errors.append(f"[{ms.relative_to(ROOT)}] Broken relative link: {b}")

    duplicates = {k: v for k, v in seen_names.items() if len(v) > 1}
    for name, locs in sorted(duplicates.items()):
        all_errors.append(f"Duplicate skill name '{name}' across: {locs}")

    total_packs = sum(pack_counts.values())
    total = core_count + total_packs

    print("=== CombineSkills Validation Summary ===")
    print(f"Core skills/       : {core_count}")
    for pname, pcnt in pack_counts.items():
        print(f"  packs/{pname:24s}: {pcnt}")
    print(f"Total pack skills  : {total_packs}")
    print(f"Total unique skills: {total}")
    print(f"Duplicate names    : {len(duplicates)}")
    print(f"Warnings           : {len(all_warnings)}")
    print(f"Errors             : {len(all_errors)}")

    if all_warnings:
        print("\n--- Warnings ---")
        for w in all_warnings:
            print(f"  WARN: {w}")

    if all_errors:
        print("\n--- Errors ---")
        for e in all_errors:
            print(f"  ERR:  {e}")
        sys.exit(1)

    print("\nValidation PASSED.")


if __name__ == "__main__":
    main()
