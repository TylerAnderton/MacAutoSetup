#!/usr/bin/env bash
# Create, repair, and prune managed Cursor asset symlinks for a consumer.
#
# Usage:
#   link-cursor-assets.sh <consumer-root> [workflow-root] [--link-source <cursor-dir>]
#
# Defaults:
#   workflow-root = <consumer-root>/workflow
#   link source   = <workflow-root>/.cursor
#
# Host double-hop (customer overlay):
#   link-cursor-assets.sh /path/to/host /path/to/host/centralized/workflow \
#     --link-source /path/to/host/centralized/.cursor
#
# MANIFEST.yml in the workflow root is the single source of truth for managed
# skill dirs, rule files, command files, and agent files.
#
# Stored symlink targets are always relative paths from the link's directory
# to the real target (never absolute).
set -euo pipefail

usage() {
  cat <<'EOF' >&2
Usage: link-cursor-assets.sh <consumer-root> [workflow-root] [--link-source <cursor-dir>]
EOF
  exit 2
}

abspath() {
  # Resolve to an absolute path without requiring GNU readlink -f.
  local target="$1"
  if [[ -d "$target" ]]; then
    (cd "$target" && pwd -P)
    return
  fi
  local dir base
  dir=$(dirname "$target")
  base=$(basename "$target")
  (cd "$dir" && printf '%s/%s\n' "$(pwd -P)" "$base")
}

resolve_symlink() {
  # Follow one symlink chain to a physical path when possible.
  local path="$1"
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$path" <<'PY'
import os, sys
print(os.path.realpath(sys.argv[1]))
PY
    return
  fi
  # Fallback: one-hop readlink + abspath of target.
  if [[ -L "$path" ]]; then
    local dest
    dest=$(readlink "$path")
    if [[ "$dest" != /* ]]; then
      dest="$(dirname "$path")/$dest"
    fi
    abspath "$dest"
  else
    abspath "$path"
  fi
}

relative_to() {
  # Path of $1 relative to directory $2.
  local target="$1"
  local from_dir="$2"
  if command -v python3 >/dev/null 2>&1; then
    python3 - "$target" "$from_dir" <<'PY'
import os, sys
print(os.path.relpath(sys.argv[1], sys.argv[2]))
PY
    return
  fi
  echo "python3 is required to compute relative symlink targets" >&2
  exit 1
}

is_under() {
  local path="$1"
  local root="$2"
  case "$path" in
    "$root"|"$root"/*) return 0 ;;
    *) return 1 ;;
  esac
}

list_contains() {
  local needle="$1"
  shift
  local item
  for item in "$@"; do
    if [[ "$item" == "$needle" ]]; then
      return 0
    fi
  done
  return 1
}

if [[ $# -lt 1 ]]; then
  usage
fi

CONSUMER_ROOT=$(abspath "$1")
shift

WORKFLOW_ROOT=""
LINK_SOURCE=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --link-source)
      [[ $# -ge 2 ]] || usage
      LINK_SOURCE=$(abspath "$2")
      shift 2
      ;;
    -h|--help)
      usage
      ;;
    *)
      if [[ -z "$WORKFLOW_ROOT" ]]; then
        WORKFLOW_ROOT=$(abspath "$1")
        shift
      else
        echo "unexpected argument: $1" >&2
        usage
      fi
      ;;
  esac
done

if [[ -z "$WORKFLOW_ROOT" ]]; then
  WORKFLOW_ROOT="${CONSUMER_ROOT}/workflow"
fi
if [[ ! -d "$WORKFLOW_ROOT" ]]; then
  echo "workflow root not found: $WORKFLOW_ROOT" >&2
  exit 1
fi
WORKFLOW_ROOT=$(abspath "$WORKFLOW_ROOT")

MANIFEST="${WORKFLOW_ROOT}/MANIFEST.yml"
if [[ ! -f "$MANIFEST" ]]; then
  echo "missing MANIFEST.yml at $MANIFEST" >&2
  exit 1
fi

if [[ -z "$LINK_SOURCE" ]]; then
  LINK_SOURCE="${WORKFLOW_ROOT}/.cursor"
fi
if [[ ! -d "$LINK_SOURCE" ]]; then
  echo "link source not found: $LINK_SOURCE" >&2
  exit 1
fi
LINK_SOURCE=$(abspath "$LINK_SOURCE")

read_manifest_list() {
  local key="$1"
  local in_section=0
  while IFS= read -r line || [[ -n "$line" ]]; do
    if [[ "$line" =~ ^([A-Za-z0-9_]+):[[:space:]]*$ ]]; then
      if [[ "${BASH_REMATCH[1]}" == "$key" ]]; then
        in_section=1
      else
        in_section=0
      fi
      continue
    fi
    if [[ $in_section -eq 1 && "$line" =~ ^[[:space:]]*-[[:space:]]+(.+)$ ]]; then
      printf '%s\n' "${BASH_REMATCH[1]}"
    fi
  done < "$MANIFEST"
}

SKILLS=()
RULES=()
COMMANDS=()
AGENTS=()
while IFS= read -r name; do
  [[ -n "$name" ]] && SKILLS+=("$name")
done < <(read_manifest_list skills)
while IFS= read -r name; do
  [[ -n "$name" ]] && RULES+=("$name")
done < <(read_manifest_list rules)
while IFS= read -r name; do
  [[ -n "$name" ]] && COMMANDS+=("$name")
done < <(read_manifest_list commands)
while IFS= read -r name; do
  [[ -n "$name" ]] && AGENTS+=("$name")
done < <(read_manifest_list agents)

if [[ ${#SKILLS[@]} -eq 0 && ${#RULES[@]} -eq 0 && ${#COMMANDS[@]} -eq 0 && ${#AGENTS[@]} -eq 0 ]]; then
  echo "MANIFEST.yml produced an empty managed set" >&2
  exit 1
fi

errors=0

ensure_link() {
  local rel="$1"
  local target="$2"
  local link_path="${CONSUMER_ROOT}/${rel}"
  local parent
  parent=$(dirname "$link_path")
  mkdir -p "$parent"

  local want
  want=$(resolve_symlink "$target")

  if [[ -L "$link_path" ]]; then
    local have stored
    have=$(resolve_symlink "$link_path")
    stored=$(readlink "$link_path")
    # Correct resolve AND relative stored text → leave alone.
    if [[ "$have" == "$want" && "$stored" != /* ]]; then
      return 0
    fi
    rm -f "$link_path"
  elif [[ -e "$link_path" ]]; then
    echo "refusing to overwrite non-symlink: $rel" >&2
    errors=$((errors + 1))
    return 0
  fi

  if [[ ! -e "$target" ]]; then
    echo "missing link target for $rel: $target" >&2
    errors=$((errors + 1))
    return 0
  fi

  local rel_target
  rel_target=$(relative_to "$want" "$parent")
  ln -s "$rel_target" "$link_path"
}

for name in "${SKILLS[@]}"; do
  ensure_link ".cursor/skills/${name}" "${LINK_SOURCE}/skills/${name}"
done
for name in "${RULES[@]}"; do
  ensure_link ".cursor/rules/${name}" "${LINK_SOURCE}/rules/${name}"
done
for name in "${COMMANDS[@]}"; do
  ensure_link ".cursor/commands/${name}" "${LINK_SOURCE}/commands/${name}"
done
for name in "${AGENTS[@]}"; do
  ensure_link ".cursor/agents/${name}" "${LINK_SOURCE}/agents/${name}"
done

prune_dir() {
  local kind="$1"
  local dir="${CONSUMER_ROOT}/.cursor/${kind}"
  [[ -d "$dir" ]] || return 0

  local managed_names=()
  case "$kind" in
    skills) managed_names=("${SKILLS[@]+"${SKILLS[@]}"}") ;;
    rules) managed_names=("${RULES[@]+"${RULES[@]}"}") ;;
    commands) managed_names=("${COMMANDS[@]+"${COMMANDS[@]}"}") ;;
    agents) managed_names=("${AGENTS[@]+"${AGENTS[@]}"}") ;;
  esac

  local entry name resolved workflow_cursor
  workflow_cursor=$(abspath "${WORKFLOW_ROOT}/.cursor")
  for entry in "$dir"/*; do
    [[ -e "$entry" || -L "$entry" ]] || continue
    name=$(basename "$entry")
    if [[ ${#managed_names[@]} -gt 0 ]] && list_contains "$name" "${managed_names[@]}"; then
      continue
    fi
    if [[ -L "$entry" ]]; then
      resolved=$(resolve_symlink "$entry")
      if is_under "$resolved" "$workflow_cursor" || is_under "$resolved" "$LINK_SOURCE"; then
        rm -f "$entry"
      fi
    fi
  done
}

prune_dir skills
prune_dir rules
prune_dir commands
prune_dir agents

if [[ $errors -ne 0 ]]; then
  echo "link-cursor-assets.sh finished with $errors error(s)" >&2
  exit 1
fi

echo "linked managed Cursor assets into ${CONSUMER_ROOT}/.cursor"
