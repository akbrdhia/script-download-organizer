# Script-Download-Organizer
A simple, fast, and interactive tool to keep your Downloads folder clean and reclaim storage space.

## Features
- **Auto-Sort (Option 1)**: Automatically moves files in the root folder into categorized subfolders (Documents, Media, Software, etc.) based on their extensions.
- **Smart Duplicate Finder (Option 6)**:
  - **Recursive Scanning**: Scans up to 10 folders deep (configurable) to find duplicate files based on MD5 hashes.
  - **Auto-Cleanup**: Move duplicates into a `Duplicates/` folder or delete them permanently to reclaim space.
- **Storage Insights (Option 7)**:
  - **Top Files**: See what's taking up the most space.
  - **Folder Distribution**: Detailed breakdown of storage usage by folder.
  - **File Type Distribution**: Insights into which file types (e.g., .zip, .pdf) consume the most space.
- **Undo Support (Option 5)**: Not happy with the result? Revert the last organization session with one click.
- **Archiver (Option 8)**: Automatically move files older than X days to an `Archive/` folder.

## Installation

### 🐧 Linux & macOS
Just run this command in your terminal:
```bash
curl -sSL https://raw.githubusercontent.com/akbrdhia/script-download-organizer/main/install.sh | bash
```

### 🪟 Windows (PowerShell)
Run this command in **PowerShell** (as User):
```powershell
powershell -ExecutionPolicy ByPass -Command "iwr -useb https://raw.githubusercontent.com/akbrdhia/script-download-organizer/main/install.ps1 | iex"
```
*Note: After installation, restart your PowerShell/Terminal, then type `organize` to start.*

---
*Manual Installation (Alternative):*
1. Download this repository as a ZIP and extract it.
2. Open **Command Prompt** (cmd) and run `install.bat`.

*Note: Make sure you have Python 3.8+ installed.*

## How to Use
Type `organize` in your terminal to open the interactive menu:
1. **Run (Organize Files)**: Sort files in your root Downloads folder.
2. **Status**: Check what needs cleaning.
3. **Dry Run**: Simulate organization without moving any files.
4. **Duplicates (Scan/Clean)**: Scan for duplicates deep in subfolders and manage them.
5. **Analyze (Storage Insights)**: Get detailed reports on your storage usage.

## Customization
Choose **Config (Settings)** (Option 9) in the menu to edit your preferences:
- **Categories**: Map file extensions to specific folders.
- **Max Depth**: Control how deep the duplicate scanner goes (default: 10).
- **Ignored Names/Prefixes**: Skip specific files or folders.

## License
This project is licensed under the MIT License.