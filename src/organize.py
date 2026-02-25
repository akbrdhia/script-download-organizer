import os
import shutil
import hashlib
import platform
from pathlib import Path
from datetime import datetime

C = {'B': '\033[1m', 'G': '\033[32m', 'R': '\033[31m', 'Y': '\033[33m', 'M': '\033[35m', 'E': '\033[0m'}

def get_file_hash(path):
    hasher = hashlib.md5()
    try:
        with open(path, 'rb') as f:
            buf = f.read(65536)
            while len(buf) > 0:
                hasher.update(buf)
                buf = f.read(65536)
        return hasher.hexdigest()
    except: return None

def get_size_format(b, factor=1024, suffix="B"):
    for unit in ["", "K", "M", "G", "T", "P"]:
        if b < factor: return f"{b:.2f}{unit}{suffix}"
        b /= factor

def get_dir_size(path):
    return sum(f.stat().st_size for f in path.glob('**/*') if f.is_file())

def run():
    # Detect Downloads folder on Windows, Linux, or macOS
    if platform.system() == "Windows":
        # Windows sometimes uses a localized name, but Path.home() / "Downloads" is standard
        dl_path = Path(os.environ.get('USERPROFILE')) / "Downloads"
    else:
        dl_path = Path.home() / "Downloads"

    log_dir = dl_path / ".organizer"
    log_dir.mkdir(exist_ok=True)
    log_path = log_dir / "organize.log"
    
    # Files to ignore (scripts and repo files)
    protected = ["run.sh", "undo.sh", "install.sh", "install.bat", "run.bat", "undo.bat", "README.md", "LICENSE"]
    protected_prefixes = ["organize", "rapihin", "undo"]

    cats = {
        "Docs": [".pdf", ".docx", ".xlsx", ".csv", ".ods", ".pptx", ".doc", ".txt", ".rtf"],
        "Media": [".png", ".jpg", ".jpeg", ".ico", ".svg", ".gif", ".webp", ".mp4", ".mkv", ".mov"],
        "Apps": [".deb", ".zip", ".AppImage", ".iso", ".exe", ".msi", ".tar.gz", ".xz", ".7z", ".rar"],
        "Dev": [".sql", ".json", ".sh", ".md", ".env", ".py", ".js", ".ts", ".html", ".css"],
        "Config": [".postman_collection.json", ".postman_environment.json"]
    }

    items = [
        i for i in dl_path.iterdir() 
        if i.is_file() and i.name not in protected 
        and not any(i.name.startswith(p) for p in protected_prefixes)
        and not i.name.startswith('.') # Ignore hidden files
    ]
    
    if not items:
        print(f"{C['Y']}Nothing to organize in {dl_path}.{C['E']}")
    else:
        seen_hashes = {}
        print(f"{C['B']}>>> ORGANIZING DOWNLOADS...{C['E']}\n")
        
        with open(log_path, "a") as log:
            log.write(f"\n--- SESSION_START: {datetime.now().strftime('%Y%m%d_%H%M%S')} ---\n")
            for i in sorted(items):
                file_hash = get_file_hash(i)
                
                if file_hash and file_hash in seen_hashes:
                    target_dir = dl_path / "Duplicates"
                    log_prefix = "DUP"
                else:
                    if file_hash: seen_hashes[file_hash] = i.name
                    main_cat = "Misc"
                    for cat, exts in cats.items():
                        if any(i.name.lower().endswith(e) for e in exts):
                            main_cat = cat
                            break
                    ext = i.suffix.lower().replace('.', '') or "no-ext"
                    target_dir = dl_path / main_cat / ext
                    log_prefix = "MOVED"

                target_dir.mkdir(parents=True, exist_ok=True)
                dest = target_dir / i.name
                if dest.exists():
                    dest = target_dir / f"{i.stem}_{int(datetime.now().timestamp())}{i.suffix}"

                try:
                    shutil.move(str(i), str(dest))
                    log.write(f"{log_prefix}: {i.name} | {target_dir.relative_to(dl_path)}/{dest.name}\n")
                    icon = f"{C['Y']}!{C['E']}" if log_prefix == "DUP" else f"{C['G']}v{C['E']}"
                    print(f"  {icon} {i.name[:35]:<35} -> {target_dir.relative_to(dl_path)}")
                except:
                    print(f"  {C['R']}x{C['E']} {i.name[:35]:<35} ERROR")

            log.write(f"--- SESSION_END ---\n")

    print(f"\n{C['B']}SIZE REPORT:{C['E']}")
    for folder in sorted(list(cats.keys()) + ["Misc", "Duplicates"]):
        p = dl_path / folder
        if p.exists():
            size = get_dir_size(p)
            if size > 0:
                print(f"  {folder:<12}: {C['M']}{get_size_format(size)}{C['E']}")
    
    print(f"\n{C['B']}Done!{C['E']}\n")

if __name__ == "__main__":
    run()
