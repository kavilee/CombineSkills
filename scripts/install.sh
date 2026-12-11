#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SKILLS_DIR="$REPO_ROOT/skills"
PACKS_DIR="$REPO_ROOT/packs"

TARGET=""
CUSTOM_DEST=""
DRY_RUN=0
ALL_PACKS=0
SELECTED_PACKS=()

usage() {
  cat <<'EOF'
CombineSkills Installer

Usage:
  install.sh --target <agent> [--pack <name>]... [--all-packs] [--dry-run]
  install.sh --dest <dir> [--pack <name>]... [--all-packs] [--dry-run]
  install.sh --list-packs
  install.sh --help

Targets:
  antigravity   Print or configure ~/.gemini/config/skills.json snippet (symlinks optional via --dest)
  claude        Symlink skills into ~/.claude/skills/
  codex         Symlink skills into ${CODEX_HOME:-~/.codex}/skills/
  cursor        Symlink skills into ~/.cursor/skills/
  all           Install for claude, codex, and cursor (plus print antigravity config)

Options:
  --pack <name>   Include an optional pack from packs/<name> (repeatable)
  --all-packs     Include all packs under packs/
  --dest <dir>    Install symlinks into a custom directory instead of agent home
  --dry-run       Show planned actions without modifying files
  --list-packs    List available optional packs and skill counts
  -h, --help      Show this help message
EOF
}

list_packs() {
  echo "Available packs in $PACKS_DIR:"
  for d in "$PACKS_DIR"/*/; do
    [ -d "$d" ] || continue
    name="$(basename "$d")"
    count="$(find "$d" -mindepth 1 -maxdepth 1 -type d | wc -l | tr -d ' ')"
    printf "  - %-26s (%s skills)\n" "$name" "$count"
  done
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --target)
      TARGET="${2:-}"
      shift 2
      ;;
    --pack)
      SELECTED_PACKS+=("${2:-}")
      shift 2
      ;;
    --all-packs)
      ALL_PACKS=1
      shift
      ;;
    --dest)
      CUSTOM_DEST="${2:-}"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --list-packs)
      list_packs
      exit 0
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ -z "$TARGET" && -z "$CUSTOM_DEST" ]]; then
  echo "Error: Specify --target <antigravity|claude|codex|cursor|all> or --dest <dir>." >&2
  usage >&2
  exit 1
fi

if [[ "$ALL_PACKS" -eq 1 ]]; then
  SELECTED_PACKS=()
  for d in "$PACKS_DIR"/*/; do
    [ -d "$d" ] || continue
    SELECTED_PACKS+=("$(basename "$d")")
  done
fi

for p in "${SELECTED_PACKS[@]+"${SELECTED_PACKS[@]}"}"; do
  if [[ ! -d "$PACKS_DIR/$p" ]]; then
    echo "Error: Pack not found: $p" >&2
    list_packs >&2
    exit 1
  fi
done

symlink_collection() {
  local src_root="$1"
  local dest_dir="$2"
  local linked=0

  if [[ "$DRY_RUN" -eq 0 ]]; then
    mkdir -p "$dest_dir"
  fi

  for skill_path in "$src_root"/*/; do
    [ -d "$skill_path" ] || continue
    [[ -f "${skill_path}SKILL.md" ]] || continue
    local skill_name
    skill_name="$(basename "$skill_path")"
    local link_path="$dest_dir/$skill_name"
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "  [dry-run] ln -sfn \"$skill_path\" \"$link_path\""
    else
      ln -sfn "${skill_path%/}" "$link_path"
    fi
    linked=$((linked + 1))
  done
  echo "  -> $linked skills linked from $src_root to $dest_dir"
}

install_to_dir() {
  local dest_dir="$1"
  echo "Installing core skills to: $dest_dir"
  symlink_collection "$SKILLS_DIR" "$dest_dir"
  for p in "${SELECTED_PACKS[@]+"${SELECTED_PACKS[@]}"}"; do
    echo "Installing pack '$p' to: $dest_dir"
    symlink_collection "$PACKS_DIR/$p" "$dest_dir"
  done
}

print_antigravity_config() {
  echo "=== Antigravity Configuration (~/.gemini/config/skills.json) ==="
  echo "Add the following entries to your global ~/.gemini/config/skills.json (or workspace .agents/skills.json):"
  echo "{"
  echo '  "entries": ['
  if [[ ${#SELECTED_PACKS[@]} -eq 0 ]]; then
    echo "    { \"path\": \"$SKILLS_DIR\" }"
  else
    echo "    { \"path\": \"$SKILLS_DIR\" },"
    local idx=0
    local total=${#SELECTED_PACKS[@]}
    for p in "${SELECTED_PACKS[@]}"; do
      idx=$((idx + 1))
      if [[ $idx -lt $total ]]; then
        echo "    { \"path\": \"$PACKS_DIR/$p\" },"
      else
        echo "    { \"path\": \"$PACKS_DIR/$p\" }"
      fi
    done
  fi
  echo "  ]"
  echo "}"
}

if [[ -n "$CUSTOM_DEST" ]]; then
  install_to_dir "$CUSTOM_DEST"
  exit 0
fi

case "$TARGET" in
  antigravity)
    print_antigravity_config
    ;;
  claude)
    install_to_dir "$HOME/.claude/skills"
    ;;
  codex)
    CODEX_BASE="${CODEX_HOME:-$HOME/.codex}"
    install_to_dir "$CODEX_BASE/skills"
    ;;
  cursor)
    install_to_dir "$HOME/.cursor/skills"
    ;;
  all)
    install_to_dir "$HOME/.claude/skills"
    CODEX_BASE="${CODEX_HOME:-$HOME/.codex}"
    install_to_dir "$CODEX_BASE/skills"
    install_to_dir "$HOME/.cursor/skills"
    echo ""
    print_antigravity_config
    ;;
  *)
    echo "Error: Unknown target '$TARGET'" >&2
    usage >&2
    exit 1
    ;;
esac
