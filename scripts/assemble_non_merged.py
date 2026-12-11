#!/usr/bin/env python3
"""Assemble standalone core skills and optional packs from .upstream/.

Deep-merged skills are created separately in Step 4; this script copies all
standalone skills cleanly, normalizes frontmatter `name:` to match directory
names, preserves supporting subdirectories (scripts, references, assets, etc.),
and verifies that every valid upstream SKILL.md is accounted for with zero
global name collisions.
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / ".upstream"
SKILLS_DIR = ROOT / "skills"
PACKS_DIR = ROOT / "packs"

# Paths excluded because they are templates, internal CI automations, test fixtures, or duplicate distro targets.
EXCLUDED_PATTERNS = [
    "anthropics-skills/template/",
    "vercel-skills-cli/.automations/",
    "vercel-skills-cli/.vc/",
    "mattpocock-skills/.changeset/",
    "trailofbits-skills/plugins/code-improver/tests/fixtures/",
    "pbakaus-impeccable/tests/",
]

# Duplicate internal copies inside a single upstream repo (canonical copy is mapped elsewhere).
DEDUP_SKIP_PREFIXES = [
    # google-skills duplicates
    "google-skills/plugins/cloud/google-cloud-developer/skills/",
    "google-skills/plugins/health/google-health-developer/skills/",
    "google-skills/plugins/home/google-home-developer/skills/",
    # pbakaus-impeccable ships identical copies into 22 agent dot-dirs; canonical is .agents/skills/impeccable
    *[
        f"pbakaus-impeccable/{d}/"
        for d in [
            ".agent",
            ".claude",
            ".cursor",
            ".devin",
            ".dsh",
            ".gemini",
            ".github",
            ".grok",
            ".hermes",
            ".kiro",
            ".omp",
            ".opencode",
            ".pi",
            ".qoder",
            ".rovodev",
            ".trae",
            ".trae-cn",
            ".veto",
            ".vibe",
            "cursor-plugin",
            "plugin",
            "workspace",
        ]
    ],
]

# Skills handled by deep merge & rewrite (mapped to their target output directory)
MERGED_SOURCES: dict[str, str] = {
    # 1. pdf
    "anthropics-skills/skills/pdf": "skills/pdf",
    "openai-skills/skills/.curated/pdf": "skills/pdf",
    "minimax-skills/skills/minimax-pdf": "skills/pdf",
    # 2. docx
    "anthropics-skills/skills/docx": "skills/docx",
    "minimax-skills/skills/minimax-docx": "skills/docx",
    # 3. xlsx
    "anthropics-skills/skills/xlsx": "skills/xlsx",
    "minimax-skills/skills/minimax-xlsx": "skills/xlsx",
    # 4. pptx
    "anthropics-skills/skills/pptx": "skills/pptx",
    "minimax-skills/skills/pptx-generator": "skills/pptx",
    "minimax-skills/plugins/pptx-plugin/skills/color-font-skill": "skills/pptx",
    "minimax-skills/plugins/pptx-plugin/skills/design-style-skill": "skills/pptx",
    "minimax-skills/plugins/pptx-plugin/skills/ppt-editing-skill": "skills/pptx",
    "minimax-skills/plugins/pptx-plugin/skills/ppt-orchestra-skill": "skills/pptx",
    "minimax-skills/plugins/pptx-plugin/skills/slide-making-skill": "skills/pptx",
    # 5. frontend-design
    "anthropics-skills/skills/frontend-design": "skills/frontend-design",
    "minimax-skills/skills/frontend-dev": "skills/frontend-design",
    "vercel-agent-skills/skills/web-design-guidelines": "skills/frontend-design",
    # 6. webapp-testing
    "anthropics-skills/skills/webapp-testing": "skills/webapp-testing",
    "openai-skills/skills/.curated/playwright": "skills/webapp-testing",
    "openai-skills/skills/.curated/playwright-interactive": "skills/webapp-testing",
    # 7. skill-creator
    "anthropics-skills/skills/skill-creator": "skills/skill-creator",
    "openai-skills/skills/.system/skill-creator": "skills/skill-creator",
    "obra-superpowers/skills/writing-skills": "skills/skill-creator",
    "mattpocock-skills/skills/productivity/writing-for-agents": "skills/skill-creator",
    # 8. code-review
    "mattpocock-skills/skills/engineering/code-review": "skills/code-review",
    "minimax-skills/.claude/skills/pr-review": "skills/code-review",
    "obra-superpowers/skills/requesting-code-review": "skills/code-review",
    "obra-superpowers/skills/receiving-code-review": "skills/code-review",
    # 9. debugging
    "mattpocock-skills/skills/engineering/diagnosing-bugs": "skills/debugging",
    "obra-superpowers/skills/systematic-debugging": "skills/debugging",
    # 10. tdd
    "mattpocock-skills/skills/engineering/tdd": "skills/tdd",
    "obra-superpowers/skills/test-driven-development": "skills/tdd",
    # 11. spec-and-planning
    "mattpocock-skills/skills/engineering/to-spec": "skills/spec-and-planning",
    "mattpocock-skills/skills/engineering/to-tickets": "skills/spec-and-planning",
    "mattpocock-skills/skills/engineering/implement-spec": "skills/spec-and-planning",
    "mattpocock-skills/skills/engineering/implement": "skills/spec-and-planning",
    "obra-superpowers/skills/writing-plans": "skills/spec-and-planning",
    "obra-superpowers/skills/executing-plans": "skills/spec-and-planning",
    # 12. security-audit
    "openai-skills/skills/.curated/security-best-practices": "skills/security-audit",
    "openai-skills/skills/.curated/security-threat-model": "skills/security-audit",
    "openai-skills/skills/.curated/security-ownership-map": "skills/security-audit",
    # 13. react-native-dev (pack)
    "vercel-agent-skills/skills/react-native-skills": "packs/mobile-and-native/react-native-dev",
    "minimax-skills/skills/react-native-dev": "packs/mobile-and-native/react-native-dev",
    # 14. vercel-deploy (pack)
    "vercel-agent-skills/skills/deploy-to-vercel": "packs/integrations-and-deploy/vercel-deploy",
    "vercel-agent-skills/skills/vercel-cli-with-tokens": "packs/integrations-and-deploy/vercel-deploy",
    "vercel-agent-skills/skills/vercel-optimize": "packs/integrations-and-deploy/vercel-deploy",
    "openai-skills/skills/.curated/vercel-deploy": "packs/integrations-and-deploy/vercel-deploy",
    # 15. cloudflare-deploy (pack)
    "openai-skills/skills/.curated/cloudflare-deploy": "packs/cloudflare/cloudflare-deploy",
    "cloudflare-skills/skills/cloudflare-app-bootstrap": "packs/cloudflare/cloudflare-deploy",
    # 16. openai-docs (pack)
    "openai-skills/skills/.curated/openai-docs": "packs/ai-platforms-and-media/openai-docs",
    "openai-skills/skills/.system/openai-docs": "packs/ai-platforms-and-media/openai-docs",
}

# Explicit standalone skill mappings: upstream skill dir (relative to .upstream) -> target dir (relative to ROOT)
STANDALONE_MAP: dict[str, str] = {
    # === Core skills/ ===
    # Engineering & Architecture
    "obra-superpowers/skills/brainstorming": "skills/brainstorming",
    "mattpocock-skills/skills/productivity/grill-me": "skills/grill-me",
    "mattpocock-skills/skills/engineering/codebase-design": "skills/codebase-design",
    "mattpocock-skills/skills/engineering/domain-modeling": "skills/domain-modeling",
    "mattpocock-skills/skills/engineering/improve-codebase-architecture": "skills/improve-codebase-architecture",
    "mattpocock-skills/skills/engineering/prototype": "skills/prototype",
    "mattpocock-skills/skills/engineering/research": "skills/research",
    "mattpocock-skills/skills/engineering/retro": "skills/retro",
    "mattpocock-skills/skills/engineering/triage": "skills/triage",
    "mattpocock-skills/skills/engineering/wayfinder": "skills/wayfinder",
    "mattpocock-skills/skills/productivity/handoff": "skills/handoff",
    "mattpocock-skills/skills/productivity/teach": "skills/teach",
    "obra-superpowers/skills/verification-before-completion": "skills/verification-before-completion",
    "obra-superpowers/skills/subagent-driven-development": "skills/subagent-driven-development",
    "obra-superpowers/skills/dispatching-parallel-agents": "skills/dispatching-parallel-agents",
    # Git, PR & Tooling
    "mattpocock-skills/skills/engineering/pr": "skills/pr",
    "openai-skills/skills/.curated/gh-address-comments": "skills/gh-address-comments",
    "openai-skills/skills/.curated/gh-fix-ci": "skills/gh-fix-ci",
    "obra-superpowers/skills/using-git-worktrees": "skills/using-git-worktrees",
    "obra-superpowers/skills/finishing-a-development-branch": "skills/finishing-a-development-branch",
    "mattpocock-skills/skills/misc/setup-pre-commit": "skills/setup-pre-commit",
    "trailofbits-skills/plugins/modern-python/skills/modern-python": "skills/modern-python",
    # Frontend, Web & Fullstack
    "vercel-agent-skills/skills/react-best-practices": "skills/react-best-practices",
    "vercel-agent-skills/skills/composition-patterns": "skills/composition-patterns",
    "vercel-agent-skills/skills/react-view-transitions": "skills/react-view-transitions",
    "cloudflare-skills/skills/web-perf": "skills/web-perf",
    "minimax-skills/skills/fullstack-dev": "skills/fullstack-dev",
    "anthropics-skills/skills/web-artifacts-builder": "skills/web-artifacts-builder",
    # Database & Data
    "supabase-agent-skills/skills/supabase-postgres-best-practices": "skills/supabase-postgres-best-practices",
    "openai-skills/skills/.curated/jupyter-notebook": "skills/jupyter-notebook",
    # Docs, Writing & Agent Tooling
    "anthropics-skills/skills/doc-coauthoring": "skills/doc-coauthoring",
    "vercel-agent-skills/skills/writing-guidelines": "skills/writing-guidelines",
    "anthropics-skills/skills/mcp-builder": "skills/mcp-builder",
    "openai-skills/skills/.curated/cli-creator": "skills/cli-creator",
    "vercel-skills-cli/skills/find-skills": "skills/find-skills",
    "openai-skills/skills/.curated/screenshot": "skills/screenshot",

    # === packs/ui-polish-suite/ ===
    "pbakaus-impeccable/.agents/skills/impeccable": "packs/ui-polish-suite/impeccable",

    # === packs/supabase/ ===
    "supabase-agent-skills/skills/supabase": "packs/supabase/supabase",

    # === packs/figma/ ===
    "openai-skills/skills/.curated/figma": "packs/figma/figma",
    "openai-skills/skills/.curated/figma-code-connect-components": "packs/figma/figma-code-connect-components",
    "openai-skills/skills/.curated/figma-create-design-system-rules": "packs/figma/figma-create-design-system-rules",
    "openai-skills/skills/.curated/figma-create-new-file": "packs/figma/figma-create-new-file",
    "openai-skills/skills/.curated/figma-generate-design": "packs/figma/figma-generate-design",
    "openai-skills/skills/.curated/figma-generate-library": "packs/figma/figma-generate-library",
    "openai-skills/skills/.curated/figma-implement-design": "packs/figma/figma-implement-design",
    "openai-skills/skills/.curated/figma-use": "packs/figma/figma-use",

    # === packs/notion/ ===
    "openai-skills/skills/.curated/notion-knowledge-capture": "packs/notion/notion-knowledge-capture",
    "openai-skills/skills/.curated/notion-meeting-intelligence": "packs/notion/notion-meeting-intelligence",
    "openai-skills/skills/.curated/notion-research-documentation": "packs/notion/notion-research-documentation",
    "openai-skills/skills/.curated/notion-spec-to-implementation": "packs/notion/notion-spec-to-implementation",

    # === packs/mobile-and-native/ ===
    "minimax-skills/skills/ios-application-dev": "packs/mobile-and-native/ios-application-dev",
    "minimax-skills/skills/android-native-dev": "packs/mobile-and-native/android-native-dev",
    "minimax-skills/skills/flutter-dev": "packs/mobile-and-native/flutter-dev",
    "minimax-skills/skills/shader-dev": "packs/mobile-and-native/shader-dev",
    "openai-skills/skills/.curated/aspnet-core": "packs/mobile-and-native/aspnet-core",
    "openai-skills/skills/.curated/winui-app": "packs/mobile-and-native/winui-app",

    # === packs/integrations-and-deploy/ ===
    "openai-skills/skills/.curated/netlify-deploy": "packs/integrations-and-deploy/netlify-deploy",
    "openai-skills/skills/.curated/render-deploy": "packs/integrations-and-deploy/render-deploy",
    "openai-skills/skills/.curated/linear": "packs/integrations-and-deploy/linear",
    "openai-skills/skills/.curated/sentry": "packs/integrations-and-deploy/sentry",
    "openai-skills/skills/.curated/define-goal": "packs/integrations-and-deploy/define-goal",
    "openai-skills/skills/.curated/yeet": "packs/integrations-and-deploy/yeet",
    "trailofbits-skills/plugins/gh-cli/skills/gh-cli": "packs/integrations-and-deploy/gh-cli",
    "trailofbits-skills/plugins/github-triage/skills/github-triage": "packs/integrations-and-deploy/github-triage",
    "trailofbits-skills/plugins/devcontainer-setup/skills/devcontainer-setup": "packs/integrations-and-deploy/devcontainer-setup",

    # === packs/ai-platforms-and-media/ ===
    "anthropics-skills/skills/claude-api": "packs/ai-platforms-and-media/claude-api",
    "openai-skills/skills/.curated/chatgpt-apps": "packs/ai-platforms-and-media/chatgpt-apps",
    "minimax-skills/skills/minimax-multimodal-toolkit": "packs/ai-platforms-and-media/minimax-multimodal-toolkit",
    "minimax-skills/skills/minimax-music-gen": "packs/ai-platforms-and-media/minimax-music-gen",
    "minimax-skills/skills/minimax-music-playlist": "packs/ai-platforms-and-media/minimax-music-playlist",
    "minimax-skills/skills/vision-analysis": "packs/ai-platforms-and-media/vision-analysis",
    "minimax-skills/skills/buddy-sings": "packs/ai-platforms-and-media/buddy-sings",
    "minimax-skills/skills/gif-sticker-maker": "packs/ai-platforms-and-media/gif-sticker-maker",
    "anthropics-skills/skills/slack-gif-creator": "packs/ai-platforms-and-media/slack-gif-creator",
    "anthropics-skills/skills/algorithmic-art": "packs/ai-platforms-and-media/algorithmic-art",
    "anthropics-skills/skills/canvas-design": "packs/ai-platforms-and-media/canvas-design",
    "anthropics-skills/skills/theme-factory": "packs/ai-platforms-and-media/theme-factory",
    "anthropics-skills/skills/brand-guidelines": "packs/ai-platforms-and-media/brand-guidelines",
    "openai-skills/skills/.system/imagegen": "packs/ai-platforms-and-media/imagegen",
    "openai-skills/skills/.curated/speech": "packs/ai-platforms-and-media/speech",
    "openai-skills/skills/.curated/transcribe": "packs/ai-platforms-and-media/transcribe",
    "openai-skills/skills/.curated/hatch-pet": "packs/ai-platforms-and-media/hatch-pet",

    # === packs/experimental-and-misc/ ===
    "mattpocock-skills/skills/engineering/ask-matt": "packs/experimental-and-misc/ask-matt",
    "mattpocock-skills/skills/engineering/grill-with-docs": "packs/experimental-and-misc/grill-with-docs",
    "mattpocock-skills/skills/engineering/setup-matt-pocock-skills": "packs/experimental-and-misc/setup-matt-pocock-skills",
    "mattpocock-skills/skills/engineering/wizard": "packs/experimental-and-misc/wizard",
    "mattpocock-skills/skills/in-progress/chief-of-staff": "packs/experimental-and-misc/chief-of-staff",
    "mattpocock-skills/skills/in-progress/claude-handoff": "packs/experimental-and-misc/claude-handoff",
    "mattpocock-skills/skills/in-progress/loop-me": "packs/experimental-and-misc/loop-me",
    "mattpocock-skills/skills/in-progress/perfect-docs": "packs/experimental-and-misc/perfect-docs",
    "mattpocock-skills/skills/in-progress/setup-ts-deep-modules": "packs/experimental-and-misc/setup-ts-deep-modules",
    "mattpocock-skills/skills/in-progress/software-factory": "packs/experimental-and-misc/software-factory",
    "mattpocock-skills/skills/in-progress/writing-beats": "packs/experimental-and-misc/writing-beats",
    "mattpocock-skills/skills/in-progress/writing-fragments": "packs/experimental-and-misc/writing-fragments",
    "mattpocock-skills/skills/in-progress/writing-shape": "packs/experimental-and-misc/writing-shape",
    "mattpocock-skills/skills/misc/git-guardrails-claude-code": "packs/experimental-and-misc/git-guardrails-claude-code",
    "mattpocock-skills/skills/misc/migrate-to-shoehorn": "packs/experimental-and-misc/migrate-to-shoehorn",
    "mattpocock-skills/skills/misc/scaffold-exercises": "packs/experimental-and-misc/scaffold-exercises",
    "mattpocock-skills/skills/productivity/grilling": "packs/experimental-and-misc/grilling",
    "mattpocock-skills/skills/productivity/to-questionnaire": "packs/experimental-and-misc/to-questionnaire",
    "mattpocock-skills/skills/productivity/wait-what": "packs/experimental-and-misc/wait-what",
    "obra-superpowers/skills/diagnosing-superpowers": "packs/experimental-and-misc/diagnosing-superpowers",
    "obra-superpowers/skills/using-superpowers": "packs/experimental-and-misc/using-superpowers",
    "anthropics-skills/skills/academy-guide": "packs/experimental-and-misc/academy-guide",
    "anthropics-skills/skills/discernment-nudge": "packs/experimental-and-misc/discernment-nudge",
    "anthropics-skills/skills/internal-comms": "packs/experimental-and-misc/internal-comms",
    "openai-skills/skills/.curated/migrate-to-codex": "packs/experimental-and-misc/migrate-to-codex",
    "openai-skills/skills/.system/plugin-creator": "packs/experimental-and-misc/plugin-creator",
    "openai-skills/skills/.system/skill-installer": "packs/experimental-and-misc/skill-installer",
    "trailofbits-skills/plugins/culture-index/skills/interpreting-culture-index": "packs/experimental-and-misc/interpreting-culture-index",
    "trailofbits-skills/plugins/let-fate-decide/skills/let-fate-decide": "packs/experimental-and-misc/let-fate-decide",
    "trailofbits-skills/plugins/goal-prompt/skills/goal-prompt": "packs/experimental-and-misc/goal-prompt",
    "trailofbits-skills/plugins/open-sourcing/skills/open-sourcing": "packs/experimental-and-misc/open-sourcing",
    "trailofbits-skills/plugins/chrome-mcp-troubleshooting/skills/chrome-mcp-troubleshooting": "packs/experimental-and-misc/chrome-mcp-troubleshooting",
    "trailofbits-skills/plugins/modern-cpp/skills/modern-cpp": "packs/experimental-and-misc/modern-cpp",
    "trailofbits-skills/plugins/writing-lean-proofs/skills/writing-lean-proofs": "packs/experimental-and-misc/writing-lean-proofs",
}


def auto_map_remaining(rel_skill_dir: str) -> str | None:
    """Route bulk domain-specific repos (google-skills, cloudflare-skills, trailofbits-skills)."""
    if rel_skill_dir.startswith("google-skills/skills/cloud/"):
        name = Path(rel_skill_dir).name
        return f"packs/google-cloud/{name}"

    if rel_skill_dir.startswith("google-skills/skills/"):
        name = Path(rel_skill_dir).name
        return f"packs/google-ecosystem/{name}"

    if rel_skill_dir.startswith("cloudflare-skills/skills/"):
        name = Path(rel_skill_dir).name
        return f"packs/cloudflare/{name}"

    if rel_skill_dir.startswith("trailofbits-skills/plugins/"):
        name = Path(rel_skill_dir).name
        return f"packs/security-trailofbits/{name}"

    return None


def normalize_frontmatter_name(skill_md: Path, target_name: str) -> None:
    """Ensure YAML frontmatter `name:` matches the directory name."""
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    if not text.startswith("---"):
        return
    parts = text.split("---", 2)
    if len(parts) < 3:
        return
    fm = parts[1]
    new_fm, count = re.subn(
        r"(?m)^name:\s*.*$",
        f"name: {target_name}",
        fm,
        count=1,
    )
    if count == 0:
        new_fm = f"\nname: {target_name}" + fm
    if new_fm != fm:
        skill_md.write_text("---" + new_fm + "---" + parts[2], encoding="utf-8")


def main() -> None:
    all_skill_mds = sorted(UPSTREAM.rglob("SKILL.md"))
    unmapped = []
    copied = []
    merged_seen = []
    target_names: dict[str, str] = {}

    for sf in all_skill_mds:
        rel_file = sf.relative_to(UPSTREAM).as_posix()
        if any(pat in rel_file for pat in EXCLUDED_PATTERNS):
            continue
        if any(rel_file.startswith(pref) for pref in DEDUP_SKIP_PREFIXES):
            continue

        rel_dir = sf.parent.relative_to(UPSTREAM).as_posix()

        if rel_dir in MERGED_SOURCES:
            target_rel = MERGED_SOURCES[rel_dir]
            t_name = Path(target_rel).name
            if t_name in target_names and target_names[t_name] != target_rel:
                raise SystemExit(f"Collision on {t_name}: {target_names[t_name]} vs {target_rel}")
            target_names[t_name] = target_rel
            merged_seen.append((rel_dir, target_rel))
            continue

        target_rel = STANDALONE_MAP.get(rel_dir) or auto_map_remaining(rel_dir)
        if not target_rel:
            unmapped.append(rel_dir)
            continue

        t_name = Path(target_rel).name
        if t_name in target_names and target_names[t_name] != target_rel:
            raise SystemExit(f"Collision on {t_name}: {target_names[t_name]} vs {target_rel}")
        target_names[t_name] = target_rel

        src_dir = UPSTREAM / rel_dir
        dst_dir = ROOT / target_rel
        if dst_dir.exists():
            shutil.rmtree(dst_dir)
        dst_dir.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(src_dir, dst_dir, symlinks=False)
        normalize_frontmatter_name(dst_dir / "SKILL.md", t_name)
        copied.append((rel_dir, target_rel))

    if unmapped:
        print("UNMAPPED SKILLS:")
        for u in unmapped:
            print(f"  - {u}")
        raise SystemExit(f"Found {len(unmapped)} unmapped skills!")

    print(f"Copied standalone skills: {len(copied)}")
    print(f"Accounted merged sources: {len(merged_seen)}")
    print(f"Total unique target skills planned: {len(target_names)}")


if __name__ == "__main__":
    main()
