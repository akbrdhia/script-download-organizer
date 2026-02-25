#!/bin/bash

# Downloads Organizer Pro - Installer
# GitHub: akbrdhia/script-download-organizer

# Function to wait for user input
pause() {
    echo ""
    read -p "Press [Enter] to exit..."
}

REPO_URL="https://github.com/akbrdhia/script-download-organizer"
INSTALL_DIR="$HOME/.local/share/downloads-organizer"
BIN_DIR="$HOME/.local/bin"

echo "------------------------------------------------"
echo "🚀 Installing Downloads Organizer Pro..."
echo "------------------------------------------------"

# 1. Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed. Please install Python 3 first."
    pause
    exit 1
fi

# 2. Check for venv module
if ! python3 -m venv --help &> /dev/null; then
    echo "❌ Error: python3-venv is not installed."
    echo "   On Ubuntu/Debian: sudo apt install python3-venv"
    pause
    exit 1
fi

# 3. Create directory structure
mkdir -p "$INSTALL_DIR" || { echo "❌ Failed to create $INSTALL_DIR"; pause; exit 1; }
mkdir -p "$BIN_DIR" || { echo "❌ Failed to create $BIN_DIR"; pause; exit 1; }

# 4. Clone or Download Source
if [ -d ".git" ]; then
    echo ">>> Current directory is a git repo. Syncing to $INSTALL_DIR..."
    rsync -av --exclude 'venv' --exclude '.organizer' ./ "$INSTALL_DIR/"
else
    if command -v git &> /dev/null; then
        echo ">>> Cloning repository..."
        if [ -d "$INSTALL_DIR/.git" ]; then
            cd "$INSTALL_DIR" && git pull
        else
            git clone "$REPO_URL" "$INSTALL_DIR"
        fi
    else
        echo ">>> Downloading source zip (Git not found)..."
        curl -sSL "$REPO_URL/archive/refs/heads/main.tar.gz" | tar xz -C "$INSTALL_DIR" --strip-components=1
    fi
fi

# 5. Setup Virtual Environment
echo ">>> Setting up virtual environment..."
cd "$INSTALL_DIR" || exit 1
python3 -m venv venv || { echo "❌ Failed to create virtual environment"; pause; exit 1; }
./venv/bin/pip install --upgrade pip --quiet
./venv/bin/pip install -e . --quiet || { echo "❌ Failed to install dependencies"; pause; exit 1; }

# 6. Create executable wrapper
echo ">>> Creating binary shortcut..."
cat <<EOF > "$BIN_DIR/organize"
#!/bin/bash
"$INSTALL_DIR/venv/bin/organize" "\$@"
EOF
chmod +x "$BIN_DIR/organize"

# 7. Add to PATH automatically if needed
echo ">>> Checking PATH..."
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    SHELL_CONFIG=""
    # Detect shell config file
    if [ -f "$HOME/.bashrc" ]; then
        SHELL_CONFIG="$HOME/.bashrc"
    elif [ -f "$HOME/.zshrc" ]; then
        SHELL_CONFIG="$HOME/.zshrc"
    fi

    if [ -n "$SHELL_CONFIG" ]; then
        if ! grep -q "$BIN_DIR" "$SHELL_CONFIG"; then
            echo "" >> "$SHELL_CONFIG"
            echo "# Added by Downloads Organizer Pro" >> "$SHELL_CONFIG"
            echo "export PATH=\"$BIN_DIR:\$PATH\"" >> "$SHELL_CONFIG"
            echo "✅ Successfully added $BIN_DIR to $SHELL_CONFIG"
            echo "⚠️  Action required: Run 'source $SHELL_CONFIG' or restart terminal to use 'organize' command."
        else
            echo "ℹ️  PATH already configured in $SHELL_CONFIG but not active in current session."
            echo "⚠️  Action required: Run 'source $SHELL_CONFIG'"
        fi
    fi
else
    echo "✅ PATH is already configured correctly."
fi

# 8. Final Instructions
echo "------------------------------------------------"
echo "✅ Installation Successful!"
echo "------------------------------------------------"
echo ""
echo "You can now run the app by typing: organize"
echo ""
echo "------------------------------------------------"
pause
