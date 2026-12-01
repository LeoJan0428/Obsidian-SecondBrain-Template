#!/usr/bin/env bash
# ==============================================================================
# no-yapping-agent: macOS / Linux Global AgentOS & Symlink Setup Script
# ==============================================================================

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$SCRIPT_DIR"

echo "[AgentOS] Configuring Git hooks and cross-platform settings..."
chmod +x "00-AgentOS/hooks/pre-commit" "00-AgentOS/hooks/commit-msg"
git config core.hooksPath "00-AgentOS/hooks"
git config --global core.hooksPath "$SCRIPT_DIR/00-AgentOS/hooks"
git config core.quotepath false
git config --global core.quotepath false
git config core.autocrlf input
git config --global core.autocrlf input

if [ ! -d "00-AgentOS/skills" ]; then
    echo "[ERROR] Canonical directory 00-AgentOS/skills not found!" >&2
    exit 1
fi

link_dir() {
    local target="$1"
    local link_path="$2"
    mkdir -p "$(dirname "$link_path")"
    if [ -L "$link_path" ] || [ ! -e "$link_path" ]; then
        ln -sfn "$target" "$link_path"
        echo "[$link_path] -> $target"
    else
        echo "[$link_path] already exists as non-symlink; skipped."
    fi
}

# Workspace tool skill symlinks
link_dir "$SCRIPT_DIR/00-AgentOS/skills" ".agents/skills"
link_dir "$SCRIPT_DIR/00-AgentOS/skills" ".claude/skills"
link_dir "$SCRIPT_DIR/00-AgentOS/skills" ".cursor/skills"

# Global Antigravity customizations (~/.gemini/config)
GLOBAL_CFG="$HOME/.gemini/config"
mkdir -p "$GLOBAL_CFG"
link_dir "$SCRIPT_DIR/00-AgentOS/skills" "$GLOBAL_CFG/skills"
link_dir "$SCRIPT_DIR/02-Areas/Software-Architecture" "$GLOBAL_CFG/playbooks"
link_dir "$SCRIPT_DIR/05-Templates" "$GLOBAL_CFG/templates"
link_dir "$SCRIPT_DIR/00-AgentOS/hooks" "$GLOBAL_CFG/hooks"

ln -sfn "$SCRIPT_DIR/00-AgentOS/hooks/antigravity_hooks.json" "$GLOBAL_CFG/hooks.json"
ln -sfn "$SCRIPT_DIR/AGENTS.md" "$GLOBAL_CFG/AGENTS.md"

echo "[AgentOS] Global hooks, skills, playbooks, templates, and AGENTS.md synchronized!"
