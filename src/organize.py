import os
import shutil
import hashlib
import platform
from pathlib import Path
from datetime import datetime

# UI Constants
C = {'B': '\033[1m', 'G': '\033[32m', 'R': '\033[31m', 'Y': '\033[33m', 'M': '\033[35m', 'E': '\033[0m'}

def get_file_hash(path):
    hasher = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            for chunk in iter(lambda: f.read(65536), b""):
                hasher.update(chunk)
        return hasher.hexdigest()
    except: return None

def format_size(size_bytes):
    if size_bytes == 0: return "0B"
    units = ("B", "KB", "MB", "GB", "TB")
    i = int(os.path.log(size_bytes, 1024)) if size_bytes > 0 else 0
    p = pow(1024, i)
    s = round(size_bytes / p, 2)
    return f"{s}{units[i]}"

# Custom math.log replacement to avoid importing math
def get_size_format(b):
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if b < 1024: return f"{b:.2f} {unit}"
        b /= 1024

def get_dir_size(path):
    return sum(f.stat().st_size for f in path.glob('**/*') if f.is_file())

def run():
    dl_path = Path(os.environ.get('USERPROFILE', Path.home())) / "Downloads"
    if not dl_path.exists():
        dl_path = Path.home() / "Downloads"

    log_dir = dl_path / ".organizer"
    log_dir.mkdir(exist_ok=True)
    log_path = log_dir / "organize.log"
    
    ignored = [
        "organize.py", "undo.py", "run.sh", "undo.sh", "install.sh", 
        "install.bat", "run.bat", "undo.bat", "README.md", "LICENSE",
        "rapihin.sh", "undo_rapihin.sh", "organize.log"
    ]
    ignored_prefixes = ["organize", "undo", "rapihin"]

    categories = {
        "Documents": [".pdf", ".docx", ".xlsx", ".csv", ".ods", ".pptx", ".doc", ".txt", ".rtf"],
        "Media": [".png", ".jpg", ".jpeg", ".ico", ".svg", ".gif", ".webp", ".mp4", ".mkv", ".mov", ".wav", ".mp3"],
        "Software": [".deb", ".zip", ".AppImage", ".iso", ".exe", ".msi", ".tar.gz", ".xz", ".7z", ".rar"],
        "Developer": [".sql", ".json", ".sh", ".md", ".env", ".py", ".js", ".ts", ".html", ".css", ".go", ".rs"],
        "System": [".postman_collection.json", ".postman_environment.json", ".ovpn", ".crt", ".key"]
    }

    files = [
        f for f in dl_path.iterdir() 
        if f.is_file() and f.name not in ignored 
        and not any(f.name.lower().startswith(p) for p in ignored_prefixes)
        and not f.name.startswith('.')
    ]
    
    if not files:
        print(f"{C['Y']}>>> Downloads folder is already clean.{C['E']}")
        return

    stats = {}
    print(f"{C['B']}>>> INITIALIZING DOWNLOADS OPTIMIZATION...{C['E']}\n")
    
    with open(log_path, "a") as log:
        log.write(f"\n--- SESSION_START: {datetime.now().isoformat()} ---\n")
        seen_hashes = {}

        for f in sorted(files):
            f_hash = get_file_hash(f)
            
            if f_hash and f_hash in seen_hashes:
                main_cat, sub_cat = "Duplicates", "md5_match"
                label = "DUPLICATE"
            else:
                if f_hash: seen_hashes[f_hash] = f.name
                main_cat = "Miscellaneous"
                for cat, exts in categories.items():
                    if any(f.name.lower().endswith(e) for e in exts):
                        main_cat = cat
                        break
                sub_cat = f.suffix.lower().replace('.', '') or "no-extension"
                label = "OPTIMIZED"

            target_dir = dl_path / main_cat / sub_cat
            target_dir.mkdir(parents=True, exist_ok=True)
            
            dest = target_dir / f.name
            if dest.exists():
                dest = target_dir / f"{f.stem}_{int(datetime.now().timestamp())}{f.suffix}"

            try:
                shutil.move(str(f), str(dest))
                rel_dest = target_dir.relative_to(dl_path) / dest.name
                log.write(f"{label}: {f.name} -> {rel_dest}\n")
                icon = f"{C['Y']}!{C['E']}" if label == "DUPLICATE" else f"{C['G']}v{C['E']}"
                print(f"  {icon} {f.name[:38]:<38} -> {main_cat}/{sub_cat}")
                
                key = f"{main_cat}/{sub_cat}"
                stats[key] = stats.get(key, 0) + 1
            except Exception as e:
                print(f"  {C['R']}x{C['E']} {f.name[:38]:<38} ERROR: {str(e)[:20]}")

        log.write(f"--- SESSION_END ---\n")

    print(f"\n{C['B']}STORAGE UTILIZATION BY CATEGORY:{C['E']}")
    for cat in sorted(list(categories.keys()) + ["Miscellaneous", "Duplicates"]):
        p = dl_path / cat
        if p.exists():
            size = get_dir_size(p)
            if size > 0:
                print(f"  {cat:<15}: {C['M']}{get_size_format(size)}{C['E']}")
    
    print(f"\n{C['B']}Process completed successfully.{C['E']}\n")

if __name__ == "__main__":
    run()
