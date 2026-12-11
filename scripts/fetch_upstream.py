#!/usr/bin/env python3
"""Shallow-clone or update all upstream skill repositories listed in SOURCES.json."""

from __future__ import annotations

import json
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES_PATH = ROOT / "SOURCES.json"
UPSTREAM_DIR = ROOT / ".upstream"


def detect_license(repo_dir: Path) -> str:
    for candidate in ("LICENSE", "LICENSE.md", "LICENSE.txt", "LICENSES"):
        path = repo_dir / candidate
        if path.is_file():
            text = path.read_text(encoding="utf-8", errors="replace")[:1200]
            lower = text.lower()
            if "apache license" in lower and "2.0" in lower:
                return "Apache-2.0"
            if "mit license" in lower or "permission is hereby granted, free of charge" in lower:
                return "MIT"
            if "bsd" in lower:
                return "BSD"
            if "attribution-sharealike 4.0" in lower:
                return "CC-BY-SA-4.0"
            if "cc-by" in lower or "creative commons" in lower:
                return "CC-BY"
            first_line = next((ln.strip() for ln in text.splitlines() if ln.strip()), "Custom")
            return f"See {candidate} ({first_line[:60]})"
        if path.is_dir():
            return f"See {candidate}/"
    return "Unspecified (no root LICENSE)"


def sync_repo(entry: dict) -> dict:
    key = entry["key"]
    url = entry["url"]
    branch = entry.get("branch", "main")
    target = UPSTREAM_DIR / key

    if (target / ".git").is_dir():
        proc = subprocess.run(
            ["git", "-C", str(target), "pull", "--ff-only"],
            capture_output=True,
            text=True,
            timeout=180,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"git pull failed for {key}: {proc.stderr.strip()}")
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        proc = subprocess.run(
            ["git", "clone", "--depth", "1", "--branch", branch, url, str(target)],
            capture_output=True,
            text=True,
            timeout=300,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"git clone failed for {key}: {proc.stderr.strip()}")

    rev = subprocess.run(
        ["git", "-C", str(target), "rev-parse", "HEAD"],
        capture_output=True,
        text=True,
        check=True,
    )
    entry["commit"] = rev.stdout.strip()
    entry["license"] = detect_license(target)
    return entry


def main() -> None:
    data = json.loads(SOURCES_PATH.read_text(encoding="utf-8"))
    repos = data["repositories"]
    UPSTREAM_DIR.mkdir(parents=True, exist_ok=True)

    updated = {}
    errors = []
    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = {pool.submit(sync_repo, dict(repo)): repo["key"] for repo in repos}
        for fut in as_completed(futures):
            key = futures[fut]
            try:
                res = fut.result()
                updated[key] = res
                print(f"[OK] {key:24s} {res['commit'][:12]}  ({res['license']})")
            except Exception as exc:
                errors.append((key, str(exc)))
                print(f"[ERR] {key}: {exc}")

    if errors:
        raise SystemExit(f"Failed syncing {len(errors)} repo(s): {errors}")

    data["repositories"] = [updated[r["key"]] for r in repos]
    data["generated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    SOURCES_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\nSynced {len(repos)} repositories into {UPSTREAM_DIR} and updated {SOURCES_PATH.name}.")


if __name__ == "__main__":
    main()
