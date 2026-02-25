# Downloads Organizer Pro

A powerful Python-based tool to automatically organize your Downloads folder into categorized subfolders by extension, with duplicate detection and undo support.

## ✨ Features

-   **Smart Categorization**: Groups files into `Docs`, `Media`, `Apps`, `Dev`, and `Config`.
-   **Granular Subfolders**: Further organizes by extension (e.g., `Media/png`, `Docs/pdf`).
-   **Duplicate Detection**: Identifies identical files using MD5 hashing and moves them to a `Duplicates` folder.
-   **Undo Support**: Easily revert the last organization session.
-   **Size Reporting**: Provides a summary of storage usage per category.
-   **Clean UI**: Minimalist terminal output with color-coded status.

# 🚀 Downloads Organizer Pro

A powerful Python-based tool to automatically organize your Downloads folder with a professional CLI and interactive menu.

## ✨ Quick Install

Run this command in your terminal:

```bash
curl -sSL https://raw.githubusercontent.com/akbrdhia/script-download-organizer/main/install.sh | bash
```

## 🚀 Usage

Simply type `organize` in your terminal to open the interactive menu.

Alternatively, use the CLI directly:
- `organize run`: Sort files now.
- `organize run --dry-run`: See what would happen.
- `organize undo`: Revert the last session.
- `organize config`: Edit your categories.

## 📜 License

MIT
