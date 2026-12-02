#!/usr/bin/env bash
set -euo pipefail

# Install English-to-Persian Translation Skill and companion skills into AI coding agent skill directories.
# Usage:
#   ./install.sh                  # Symlinks into detected agent stores (~/.claude/skills, etc.)
#   ./install.sh --copy           # Copies folders instead of symlinking
#   ./install.sh --target DIR     # Installs into a specific directory

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="$REPO_DIR/skills"
MODE="symlink"
CUSTOM_TARGET=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --copy) MODE="copy"; shift ;;
    --symlink) MODE="symlink"; shift ;;
    --target) CUSTOM_TARGET="${2:-}"; shift 2 ;;
    -h|--help)
      echo "Usage: ./install.sh [--symlink|--copy] [--target DIR]"
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

DEFAULT_STORES=(
  "$HOME/.claude/skills"
  "$HOME/.codex/skills"
  "$HOME/.gemini/config/skills"
  "$HOME/.config/opencode/skills"
  "$HOME/.agents/skills"
  "$HOME/.hermes/skills"
)

if [[ -n "$CUSTOM_TARGET" ]]; then
  TARGETS=("$CUSTOM_TARGET")
else
  TARGETS=()
  for store in "${DEFAULT_STORES[@]}"; do
    parent="$(dirname "$store")"
    if [[ -d "$parent" ]]; then
      TARGETS+=("$store")
    fi
  done
  if [[ ${#TARGETS[@]} -eq 0 ]]; then
    TARGETS=("$HOME/.agents/skills")
  fi
fi

for target in "${TARGETS[@]}"; do
  mkdir -p "$target"
  echo "Installing into $target ($MODE)..."
  for skill_dir in "$SKILLS_SRC"/*/; do
    skill_name="$(basename "$skill_dir")"
    dest="$target/$skill_name"
    if [[ -L "$dest" ]]; then
      rm "$dest"
    elif [[ -e "$dest" ]]; then
      echo "  [skip] $dest already exists (not overwriting existing directory)"
      continue
    fi
    if [[ "$MODE" == "copy" ]]; then
      cp -R "${skill_dir%/}" "$dest"
    else
      ln -s "${skill_dir%/}" "$dest"
    fi
    echo "  [ok] $skill_name"
  done
done

echo "Done."
