#!/bin/bash

# Downloads Organizer Pro - Remote Installer
# GitHub: akbrdhia/script-download-organizer

set -e

REPO_URL="https://github.com/akbrdhia/script-download-organizer"
INSTALL_DIR="$HOME/.local/share/downloads-organizer"
BIN_DIR="$HOME/.local/bin"

echo "------------------------------------------------"
echo "🚀 Installing Downloads Organizer Pro..."
echo "------------------------------------------------"

# 1. Check for Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Error: Python3 is not installed."
    exit 1
fi

# 2. Create directory structure
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"

# 3. Clone or Download Source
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

# 4. Setup Virtual Environment
echo ">>> Setting up virtual environment..."
cd "$INSTALL_DIR"
python3 -m venv venv
./venv/bin/pip install --upgrade pip
./venv/bin/pip install -e .

# 5. Create executable wrapper
echo ">>> Creating binary shortcut..."
cat <<EOF > "$BIN_DIR/organize"
#!/bin/bash
"$INSTALL_DIR/venv/bin/organize" "\$@"
EOF
chmod +x "$BIN_DIR/organize"

# 6. Final Instructions
echo "------------------------------------------------"
echo "✅ Installation Successful!"
echo "------------------------------------------------"
echo ""
echo "You can now run the app by typing: organize"
echo ""
# Check if BIN_DIR is in PATH
if [[ ":$PATH:" != *":$BIN_DIR:"* ]]; then
    echo "⚠️  Note: You need to add $BIN_DIR to your PATH."
    echo "   Add this to your .bashrc or .zshrc:"
    echo "   export PATH=\"\$HOME/.local/bin:\$PATH\""
fi
echo "------------------------------------------------"
