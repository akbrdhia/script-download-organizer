#!/bin/bash

# Downloads Organizer Pro - Uninstaller
# GitHub: akbrdhia/script-download-organizer

# Colors and Styles
CYAN='\033[0;36m'
GREEN='\033[0;32m'
RED='\033[0;31m'
DIM='\033[0;2m'
NC='\033[0m' # No Color

INSTALL_DIR="$HOME/.local/share/downloads-organizer"
BIN_FILE="$HOME/.local/bin/organize"
CONFIG_DIR="$HOME/.config/downloads-organizer"

clear
echo -e "${RED}================================================${NC}"
echo -e "${RED}       DOWNLOADS ORGANIZER PRO UNINSTALLER      ${NC}"
echo -e "${RED}================================================${NC}"
echo ""

# Ask for confirmation
read -p "Are you sure you want to uninstall Downloads Organizer Pro? (y/N): " confirm
if [[ $confirm != [yY] && $confirm != [yY][eE][sS] ]]; then
    echo -e "${CYAN}Uninstall cancelled.${NC}"
    exit 0
fi

# 1. Remove binary
printf "${CYAN}  > ${NC}Removing executable binary... "
if [ -f "$BIN_FILE" ]; then
    rm "$BIN_FILE"
    echo -e "${GREEN}DONE${NC}"
else
    echo -e "${DIM}NOT FOUND${NC}"
fi

# 2. Remove installation directory
printf "${CYAN}  > ${NC}Removing source files & environment... "
if [ -d "$INSTALL_DIR" ]; then
    rm -rf "$INSTALL_DIR"
    echo -e "${GREEN}DONE${NC}"
else
    echo -e "${DIM}NOT FOUND${NC}"
fi

# 3. Ask to remove configuration
echo ""
read -p "Do you also want to remove your configuration and history? (y/N): " rm_config
if [[ $rm_config == [yY] || $rm_config == [yY][eE][sS] ]]; then
    printf "${CYAN}  > ${NC}Removing configuration... "
    if [ -d "$CONFIG_DIR" ]; then
        rm -rf "$CONFIG_DIR"
        echo -e "${GREEN}DONE${NC}"
    else
        echo -e "${DIM}NOT FOUND${NC}"
    fi
fi

# 4. PATH cleanup reminder
echo ""
echo -e "${CYAN}  > ${NC}Checking shell configuration for PATH entry..."
SHELL_CONFIG=""
if [ -f "$HOME/.bashrc" ]; then SHELL_CONFIG="$HOME/.bashrc";
elif [ -f "$HOME/.zshrc" ]; then SHELL_CONFIG="$HOME/.zshrc"; fi

if [ -n "$SHELL_CONFIG" ]; then
    if grep -q "downloads-organizer" "$SHELL_CONFIG"; then
        echo -e "    ${RED}!${NC} Found PATH entry in $SHELL_CONFIG"
        echo -e "    Please manually remove the lines containing 'downloads-organizer' from that file."
    else
        echo -e "    ${GREEN}✔${NC} No entry found in $SHELL_CONFIG"
    fi
fi

echo ""
echo -e "${GREEN}------------------------------------------------${NC}"
echo -e "${GREEN}       UNINSTALLATION COMPLETED SUCCESSFULLY!   ${NC}"
echo -e "${GREEN}------------------------------------------------${NC}"
echo -e "${DIM}Thanks for using Downloads Organizer Pro.${NC}"
echo ""
