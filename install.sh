#!/bin/bash

# Ganti ini sama URL GitHub lu nanti kalo udah di-upload
GITHUB_USER="your-username"
REPO_NAME="downloads-organizer"
BRANCH="main"
RAW_URL="https://raw.githubusercontent.com/$GITHUB_USER/$REPO_NAME/$BRANCH"

DL_PATH="$HOME/Downloads"
ORG_DIR="$DL_PATH/.organizer"

echo "🚀 Memulai Instalasi Downloads Organizer Pro..."

# 1. Bikin folder tersembunyi
mkdir -p "$ORG_DIR"

# 2. Download otaknya (kalo dijalanin via curl)
echo "📥 Mendownload komponen..."
curl -s -o "$ORG_DIR/organize.py" "$RAW_URL/src/organize.py"
curl -s -o "$ORG_DIR/undo.py" "$RAW_URL/src/undo.py"

# 3. Bikin Launchers di folder Downloads
echo "📂 Membuat tombol rapihin..."

cat <<EOF > "$DL_PATH/rapihin.sh"
#!/bin/bash
python3 "$ORG_DIR/organize.py"
echo ""
read -n 1 -s -r -p "Selesai! Tekan apa aja buat tutup..."
echo ""
EOF

cat <<EOF > "$DL_PATH/undo_rapihin.sh"
#!/bin/bash
python3 "$ORG_DIR/undo.py"
echo ""
read -n 1 -s -r -p "Undo Selesai! Tekan apa aja buat tutup..."
echo ""
EOF

# 4. Set Permissions
chmod +x "$DL_PATH/rapihin.sh" "$DL_PATH/undo_rapihin.sh" "$ORG_DIR/organize.py" "$ORG_DIR/undo.py"

echo "✅ Instalasi Selesai!"
echo "✨ Sekarang folder Downloads lu punya tombol 'rapihin.sh' dan 'undo_rapihin.sh'."
echo "🔥 Menjalankan perapihan pertama kali..."

python3 "$ORG_DIR/organize.py"
