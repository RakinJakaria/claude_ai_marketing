#!/bin/bash
# ============================================================================
# Claude AI Marketing Suite — Installer
# ============================================================================
# Installs the marketing commands and agents into your Claude Code setup.
#
# Usage:
#   chmod +x install.sh && ./install.sh
#   ./install.sh --global    # Install for all projects (user-level)
#   ./install.sh --local     # Install for current project only (default)
#   ./install.sh --pdf       # Also install PDF dependencies
#   ./install.sh --help      # Show help
# ============================================================================

set -e

# ── Colors ────────────────────────────────────────────────────────────────────
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
BOLD='\033[1m'
RESET='\033[0m'

# ── Config ────────────────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="$SCRIPT_DIR"
INSTALL_MODE="local"
INSTALL_PDF=false
COMMANDS_SRC="$REPO_DIR/.claude/commands"

# ── Functions ─────────────────────────────────────────────────────────────────

print_banner() {
    echo ""
    echo -e "${PURPLE}${BOLD}"
    echo "  ╔════════════════════════════════════════════════════╗"
    echo "  ║      Claude AI Marketing Suite — Installer         ║"
    echo "  ║      18 Commands · 7 Agents · 4 Scripts            ║"
    echo "  ╚════════════════════════════════════════════════════╝"
    echo -e "${RESET}"
}

print_help() {
    echo ""
    echo -e "${BOLD}Usage:${RESET} ./install.sh [OPTIONS]"
    echo ""
    echo -e "${BOLD}Options:${RESET}"
    echo "  --global     Install at user level (~/.claude/commands/) [available in all projects]"
    echo "  --local      Install at project level (.claude/commands/) [default, current project only]"
    echo "  --pdf        Also install Python PDF dependencies (pip install reportlab)"
    echo "  --help       Show this help message"
    echo ""
    echo -e "${BOLD}Examples:${RESET}"
    echo "  ./install.sh                    # Local install"
    echo "  ./install.sh --global           # Global install"
    echo "  ./install.sh --global --pdf     # Global install with PDF support"
    echo ""
}

check_claude_code() {
    if ! command -v claude &>/dev/null; then
        echo -e "${YELLOW}⚠  Claude Code CLI not found in PATH.${RESET}"
        echo "   Install it from: https://docs.anthropic.com/claude/docs/claude-code"
        echo "   Commands will be installed but won't be active until Claude Code is installed."
        echo ""
    else
        CLAUDE_VERSION=$(claude --version 2>/dev/null || echo "unknown")
        echo -e "${GREEN}✓  Claude Code detected: ${CYAN}${CLAUDE_VERSION}${RESET}"
    fi
}

check_python() {
    if command -v python3 &>/dev/null; then
        PYTHON_VERSION=$(python3 --version 2>&1)
        echo -e "${GREEN}✓  Python detected: ${CYAN}${PYTHON_VERSION}${RESET}"
        return 0
    else
        echo -e "${YELLOW}⚠  Python 3 not found. Scripts will not be usable.${RESET}"
        return 1
    fi
}

install_commands() {
    local target_dir="$1"
    local count=0
    local errors=0

    echo ""
    echo -e "${BOLD}Installing commands to:${RESET} ${CYAN}${target_dir}${RESET}"
    echo ""

    mkdir -p "$target_dir"

    for cmd_file in "$COMMANDS_SRC"/*.md; do
        if [ -f "$cmd_file" ]; then
            cmd_name=$(basename "$cmd_file" .md)
            cp "$cmd_file" "$target_dir/"
            echo -e "  ${GREEN}✓${RESET} /${cmd_name}"
            ((count++)) || true
        fi
    done

    echo ""
    echo -e "${GREEN}${BOLD}✓ ${count} commands installed${RESET}"
    return $errors
}

make_scripts_executable() {
    echo ""
    echo -e "${BOLD}Making scripts executable...${RESET}"
    chmod +x "$REPO_DIR/scripts/"*.py 2>/dev/null || true
    echo -e "${GREEN}✓  Scripts are executable${RESET}"
}

install_pdf_deps() {
    echo ""
    echo -e "${BOLD}Installing PDF dependencies...${RESET}"
    if command -v pip3 &>/dev/null; then
        pip3 install reportlab --quiet && \
            echo -e "${GREEN}✓  reportlab installed successfully${RESET}" || \
            echo -e "${RED}✗  Failed to install reportlab. Try: pip3 install reportlab${RESET}"
    elif command -v pip &>/dev/null; then
        pip install reportlab --quiet && \
            echo -e "${GREEN}✓  reportlab installed successfully${RESET}" || \
            echo -e "${RED}✗  Failed to install reportlab. Try: pip install reportlab${RESET}"
    else
        echo -e "${YELLOW}⚠  pip not found. Install reportlab manually: pip install reportlab${RESET}"
    fi
}

print_success() {
    local target_dir="$1"
    echo ""
    echo -e "${PURPLE}${BOLD}════════════════════════════════════════${RESET}"
    echo -e "${GREEN}${BOLD}  Installation Complete!${RESET}"
    echo -e "${PURPLE}${BOLD}════════════════════════════════════════${RESET}"
    echo ""
    echo -e "${BOLD}Installed to:${RESET} ${CYAN}$target_dir${RESET}"
    echo ""
    echo -e "${BOLD}Available commands in Claude Code:${RESET}"
    echo ""
    echo "  /market <url>        → Quick marketing overview"
    echo "  /audit <url>         → Full 8-dimension audit"
    echo "  /copy <url>          → Copy optimization"
    echo "  /email <brand> <goal>→ Email sequences"
    echo "  /social <brand>      → Social media calendar"
    echo "  /seo <url>           → SEO deep analysis"
    echo "  /funnel <url>        → Funnel optimization"
    echo "  /persona <brand>     → Customer personas"
    echo "  /competitor <url>    → Competitive intel"
    echo "  /ads <brand>         → Multi-platform ad copy"
    echo "  /brand <url>         → Brand voice guide"
    echo "  /content <brand>     → Content strategy"
    echo "  /report <url>        → PDF-ready report"
    echo "  /hashtag <niche>     → Hashtag strategy"
    echo "  /roi <channel> <budget> → ROI calculator"
    echo "  /landing <product>   → Landing page copy"
    echo "  /influencer <brand>  → Influencer strategy"
    echo "  /ab-test <element>   → A/B test variants"
    echo ""
    echo -e "${BOLD}Python Scripts:${RESET}"
    echo "  python3 scripts/analyze.py <url>           → Analyze any website"
    echo "  python3 scripts/pdf_report.py -i r.md -o r.pdf → Export to PDF"
    echo "  python3 scripts/roi_calculator.py -i       → Interactive ROI calc"
    echo "  python3 scripts/fetch_page.py <url>        → Fetch page content"
    echo ""
    echo -e "${BOLD}Get started:${RESET}"
    echo "  Open Claude Code and type: /audit https://yourwebsite.com"
    echo ""
}

# ── Parse Arguments ──────────────────────────────────────────────────────────

for arg in "$@"; do
    case $arg in
        --global)
            INSTALL_MODE="global"
            ;;
        --local)
            INSTALL_MODE="local"
            ;;
        --pdf)
            INSTALL_PDF=true
            ;;
        --help|-h)
            print_banner
            print_help
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $arg${RESET}"
            print_help
            exit 1
            ;;
    esac
done

# ── Set Target Directory ──────────────────────────────────────────────────────

if [ "$INSTALL_MODE" = "global" ]; then
    TARGET_DIR="$HOME/.claude/commands"
    echo -e "${CYAN}Mode: ${BOLD}Global${RESET}${CYAN} (available in all Claude Code projects)${RESET}"
else
    # Find project root (look for .claude directory or use current dir)
    if [ -d "$REPO_DIR/.claude" ]; then
        TARGET_DIR="$REPO_DIR/.claude/commands"
    else
        TARGET_DIR="$(pwd)/.claude/commands"
    fi
    echo -e "${CYAN}Mode: ${BOLD}Local${RESET}${CYAN} (current project only)${RESET}"
fi

# ── Run Installation ──────────────────────────────────────────────────────────

print_banner
check_claude_code
check_python

install_commands "$TARGET_DIR"
make_scripts_executable

if [ "$INSTALL_PDF" = true ]; then
    install_pdf_deps
fi

print_success "$TARGET_DIR"
