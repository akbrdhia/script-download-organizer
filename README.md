# Downloads Organizer Pro

A powerful Python-based tool to automatically organize your Downloads folder into categorized subfolders by extension, with duplicate detection and undo support.

## ✨ Features

-   **Smart Categorization**: Groups files into `Docs`, `Media`, `Apps`, `Dev`, and `Config`.
-   **Granular Subfolders**: Further organizes by extension (e.g., `Media/png`, `Docs/pdf`).
-   **Duplicate Detection**: Identifies identical files using MD5 hashing and moves them to a `Duplicates` folder.
-   **Undo Support**: Easily revert the last organization session.
-   **Size Reporting**: Provides a summary of storage usage per category.
-   **Clean UI**: Minimalist terminal output with color-coded status.

## 🚀 Installation & Usage

1. Clone this repository to your `Downloads` folder (or anywhere you like).
2. Make the scripts executable:
   ```bash
   chmod +x run.sh undo.sh
   ```
3. Run the organizer:
   ```bash
   ./run.sh
   ```
4. Need to revert? Just run:
   ```bash
   ./undo.sh
   ```

## 🛠️ Configuration

You can customize the categories and extensions in `src/organize.py`.

## 📜 License

MIT
