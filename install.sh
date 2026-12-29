#!/bin/sh
set -eu

repo_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
codex_dir=${CODEX_HOME:-"$HOME/.codex"}
opencode_dir=${OPENCODE_CONFIG_DIR:-"$HOME/.config/opencode"}
state_dir=${AGENT_CONFIG_STATE_HOME:-"$HOME/.local/share/agent-config"}

auto_allow=0
for argument in "$@"; do
  case "$argument" in
    --auto-allow) auto_allow=1 ;;
    --help|-h)
      printf '%s\n' \
        'Usage: install.sh [--auto-allow]' \
        '' \
        '--auto-allow sets OpenCode permissions to an allow-all rule and Codex approval_policy to never in the generic layer.' \
        'Without it, this layer uses its normal permission and approval settings.' \
        'Later configuration layers retain precedence.'
      exit 0
      ;;
    *)
      printf 'Unknown option: %s\nUsage: install.sh [--auto-allow]\n' "$argument" >&2
      exit 1
      ;;
  esac
done

set --
if [ "$auto_allow" -eq 1 ]; then
  set -- --opencode-auto-allow --codex-auto-allow
fi

command -v python3 >/dev/null 2>&1 || {
  printf '%s\n' "Python 3 is required to rebuild configuration layers." >&2
  exit 1
}

python3 -B "$repo_dir/scripts/prepare_advisor.py" --root "$repo_dir"

python3 -B "$repo_dir/scripts/apply_layer.py" \
  --id generic \
  --root "$repo_dir" \
  --opencode-config opencode.base.jsonc \
  --codex-config codex/config.toml \
  --opencode-commands commands \
  --opencode-skills skills \
  --codex-agents codex/agents \
  --codex-skills skills \
  --codex-home "$codex_dir" \
  --opencode-home "$opencode_dir" \
  --state-home "$state_dir" \
  "$@"
