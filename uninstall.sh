#!/bin/bash
# ============================================================================
# Claude AI Marketing Suite — Uninstaller
# ============================================================================
# Removes installed commands from Claude Code setup.
#
# Usage:
#   chmod +x uninstall.sh && ./uninstall.sh
#   ./uninstall.sh --global    # Remove from user-level commands
#   ./uninstall.sh --local     # Remove from project-level commands (default)
#   ./uninstall.sh --all       # Remove from both locations
# ============================================================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Commands installed by this suite
COMMANDS=(
    "market" "audit" "copy" "email" "social" "seo" "funnel"
    "persona" "competitor" "ads" "brand" "content" "report"
    "hashtag" "roi" "landing" "influencer" "ab-test"
)

print_banner() {
    echo ""
    echo -e "${RED}${BOLD}"
    echo "  ╔════════════════════════════════════════════════════╗"
    echo "  ║      Claude AI Marketing Suite — Uninstaller       ║"
    echo "  ╚════════════════════════════════════════════════════╝"
    echo -e "${RESET}"
}

remove_from() {
    local dir="$1"
    local removed=0
    local not_found=0

    if [ ! -d "$dir" ]; then
        echo -e "${YELLOW}  Directory not found: $dir${RESET}"
        return
    fi

    echo -e "${BOLD}Removing from:${RESET} ${CYAN}$dir${RESET}"
    echo ""

    for cmd in "${COMMANDS[@]}"; do
        local file="$dir/${cmd}.md"
        if [ -f "$file" ]; then
            rm "$file"
            echo -e "  ${GREEN}✓${RESET} Removed /${cmd}"
            ((removed++)) || true
        else
            ((not_found++)) || true
        fi
    done

    echo ""
    echo -e "${GREEN}  Removed: ${removed} commands${RESET}"
    if [ "$not_found" -gt 0 ]; then
        echo -e "${YELLOW}  Not found: ${not_found} commands (already removed or not installed)${RESET}"
    fi
}

REMOVE_LOCAL=false
REMOVE_GLOBAL=false

for arg in "$@"; do
    case $arg in
        --local)
            REMOVE_LOCAL=true
            ;;
        --global)
            REMOVE_GLOBAL=true
            ;;
        --all)
            REMOVE_LOCAL=true
            REMOVE_GLOBAL=true
            ;;
        --help|-h)
            echo "Usage: ./uninstall.sh [--local | --global | --all]"
            echo "  Default: --local"
            exit 0
            ;;
    esac
done

# Default to local if nothing specified
if [ "$REMOVE_LOCAL" = false ] && [ "$REMOVE_GLOBAL" = false ]; then
    REMOVE_LOCAL=true
fi

print_banner

echo -e "${YELLOW}This will remove Claude AI Marketing Suite commands.${RESET}"
echo ""
read -p "Are you sure? (y/N): " confirm
if [[ "$confirm" != "y" && "$confirm" != "Y" ]]; then
    echo "Uninstall cancelled."
    exit 0
fi

echo ""

if [ "$REMOVE_LOCAL" = true ]; then
    remove_from "$SCRIPT_DIR/.claude/commands"
fi

if [ "$REMOVE_GLOBAL" = true ]; then
    remove_from "$HOME/.claude/commands"
fi

echo ""
echo -e "${GREEN}${BOLD}Uninstall complete.${RESET}"
echo ""
echo "To reinstall: ./install.sh"
echo ""
