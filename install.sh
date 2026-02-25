#!/bin/bash

# Configuration - Replace with your details after pushing to GitHub
GITHUB_USER="your-username"
REPO_NAME="downloads-organizer"
BRANCH="main"
RAW_URL="https://raw.githubusercontent.com/$GITHUB_USER/$REPO_NAME/$BRANCH"

DL_PATH="$HOME/Downloads"
ORG_DIR="$DL_PATH/.organizer"

echo "-----------------------------------------------------"
echo "🚀 Downloads Organizer Pro - Standalone Setup"
echo "-----------------------------------------------------"

# 1. Create directory structure
mkdir -p "$ORG_DIR"

# 2. Download core components
echo ">>> Downloading core modules..."
curl -s -o "$ORG_DIR/organize.py" "$RAW_URL/src/organize.py"
curl -s -o "$ORG_DIR/undo.py" "$RAW_URL/src/undo.py"

# 3. Create Launchers
echo ">>> Generating executable launchers..."

cat <<EOF > "$DL_PATH/organize.sh"
#!/bin/bash
python3 "$ORG_DIR/organize.py"
echo ""
read -n 1 -s -r -p "Process completed. Press any key to exit..."
echo ""
EOF

cat <<EOF > "$DL_PATH/undo_last.sh"
#!/bin/bash
python3 "$ORG_DIR/undo.py"
echo ""
read -n 1 -s -r -p "Rollback completed. Press any key to exit..."
echo ""
EOF

# 4. Finalize permissions
chmod +x "$DL_PATH/organize.sh" "$DL_PATH/undo_last.sh" "$ORG_DIR/organize.py" "$ORG_DIR/undo.py"

echo "✅ Setup successful."
echo "✨ Launchers created: 'organize.sh' and 'undo_last.sh' in your Downloads folder."
echo "-----------------------------------------------------"
echo ">>> Running initial optimization..."
echo ""

python3 "$ORG_DIR/organize.py"
