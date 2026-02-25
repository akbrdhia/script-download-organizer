#!/bin/bash

# Downloads Organizer Pro - Installer
# GitHub: akbrdhia/script-download-organizer

# Colors and Styles
CYAN='\033[0;36m'
GREEN='\033[0;32m'
RED='\033[0;31m'
DIM='\033[0;2m'
NC='\033[0m' # No Color

# Function to wait for user input
pause() {
    echo ""
    printf "${DIM}Press [Enter] to exit...${NC}\n"
    read -r
}

REPO_URL="https://github.com/akbrdhia/script-download-organizer"
INSTALL_DIR="$HOME/.local/share/downloads-organizer"
BIN_DIR="$HOME/.local/bin"

clear
echo -e "${CYAN}================================================${NC}"
echo -e "${CYAN}        DOWNLOADS ORGANIZER PRO INSTALLER       ${NC}"
echo -e "${CYAN}================================================${NC}"
echo ""

# 1. Check for Python
printf "${CYAN}  > ${NC}Checking dependencies... "
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}FAILED${NC}"
    echo -e "    Error: Python3 is not installed."
    pause
    exit 1
fi
echo -e "${GREEN}OK${NC}"

# 2. Check for venv module
printf "${CYAN}  > ${NC}Checking python3-venv... "
if ! python3 -m venv --help &> /dev/null; then
    echo -e "${RED}FAILED${NC}"
    echo -e "    Error: python3-venv is missing."
    echo -e "    Fix: sudo apt install python3-venv"
    pause
    exit 1
fi
echo -e "${GREEN}OK${NC}"

# 3. Create directory structure
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# 4. Clone or Download Source
echo -e "${CYAN}  > ${NC}Syncing source files:"
if [ -d ".git" ] && [ -f "pyproject.toml" ]; then
    rsync -av --exclude 'venv' --exclude '.organizer' --exclude '.git' ./ "$INSTALL_DIR/" | grep -E '\.(py|json|sh|md|toml|txt)$' | while read -r file; do
        printf "    ${DIM}→${NC} %-40s ${GREEN}OK${NC}\n" "$file"
    done
else
    if command -v git &> /dev/null; then
        if [ -d "$INSTALL_DIR/.git" ]; then
            printf "    ${DIM}updating via git...${NC} "
            cd "$INSTALL_DIR" && git pull -q &> /dev/null
        else
            printf "    ${DIM}cloning from github...${NC} "
            git clone -q "$REPO_URL" "$INSTALL_DIR" &> /dev/null
        fi
    else
        printf "    ${DIM}downloading tarball...${NC} "
        curl -sSL "$REPO_URL/archive/refs/heads/main.tar.gz" | tar xz -C "$INSTALL_DIR" --strip-components=1 &> /dev/null
    fi
    echo -e "${GREEN}DONE${NC}"
fi

# 5. Setup Virtual Environment
printf "${CYAN}  > ${NC}Setting up environment... "
cd "$INSTALL_DIR" || exit 1
python3 -m venv venv &> /dev/null
./venv/bin/pip install --upgrade pip &> /dev/null
./venv/bin/pip install -e . &> /dev/null
echo -e "${GREEN}DONE${NC}"

# 6. Create executable wrapper
printf "${CYAN}  > ${NC}Finalizing binary... "
cat <<EOF > "$BIN_DIR/organize"
#!/bin/bash
"$INSTALL_DIR/venv/bin/organize" "\$@"
EOF
chmod +x "$BIN_DIR/organize"
echo -e "${GREEN}DONE${NC}"

# 7. Add to PATH automatically if needed
echo ""
printf "${CYAN}  > ${NC}Checking PATH configuration... "
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    SHELL_CONFIG=""
    if [ -f "$HOME/.bashrc" ]; then SHELL_CONFIG="$HOME/.bashrc";
    elif [ -f "$HOME/.zshrc" ]; then SHELL_CONFIG="$HOME/.zshrc"; fi

    if [ -n "$SHELL_CONFIG" ]; then
        if ! grep -q "$BIN_DIR" "$SHELL_CONFIG"; then
            echo -e "${RED}REPAIRED${NC}"
            echo "" >> "$SHELL_CONFIG"
            echo "# Added by Downloads Organizer Pro" >> "$SHELL_CONFIG"
            echo "export PATH=\"$BIN_DIR:\$PATH\"" >> "$SHELL_CONFIG"
            echo -e "    Added $BIN_DIR to $SHELL_CONFIG"
        else
            echo -e "${GREEN}ALREADY SET${NC}"
        fi
    fi
else
    echo -e "${GREEN}OK${NC}"
fi

# 8. Final Instructions
echo ""
echo -e "${GREEN}------------------------------------------------${NC}"
echo -e "${GREEN}       INSTALLATION COMPLETED SUCCESSFULLY!     ${NC}"
echo -e "${GREEN}------------------------------------------------${NC}"
echo ""
echo -e "${CYAN}  What's New in v1.0.0:${NC}"
echo -e "  ${DIM}•${NC} Persistent Interactive Menu (no more auto-exit)"
echo -e "  ${DIM}•${NC} Smart Duplicate Cleanup (reclaim your storage)"
echo -e "  ${DIM}•${NC} Performance Boost (optimized file scanning)"
echo -e "  ${DIM}•${NC} Organization History (track your cleanups)"
echo -e "  ${DIM}•${NC} Automated PATH setup for Bash and Zsh"
echo ""
echo -e "  Type ${CYAN}organize${NC} to start."
echo -e "  ${DIM}Note: You might need to run 'source ~/.bashrc' first.${NC}"
echo ""
pause
