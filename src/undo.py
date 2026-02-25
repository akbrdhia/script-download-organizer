import os
import shutil
from pathlib import Path

C = {'B': '\033[1m', 'G': '\033[32m', 'R': '\033[31m', 'Y': '\033[33m', 'E': '\033[0m'}

def undo():
    dl_path = Path.home() / "Downloads"
    log_path = dl_path / ".organizer" / "organize.log"
    
    if not log_path.exists():
        print(f"{C['R']}No log found.{C['E']}")
        return

    with open(log_path, "r") as f:
        lines = f.readlines()

    last_session = []
    in_session = False
    for line in reversed(lines):
        if "--- SESSION_END ---" in line:
            in_session = True
            continue
        if "--- SESSION_START" in line:
            if in_session: break
            continue
        if in_session and "MOVED:" in line:
            last_session.append(line.strip())

    if not last_session:
        print(f"{C['Y']}No data to undo.{C['E']}")
        return

    print(f"{C['B']}>>> UNDOING LAST SESSION ({len(last_session)} files)...{C['E']}")

    for entry in last_session:
        try:
            _, paths = entry.split("MOVED: ")
            orig_name, rel_path = paths.split(" | ")
            current_pos = dl_path / rel_path
            target_pos = dl_path / orig_name
            
            if current_pos.exists():
                if target_pos.exists() and current_pos != target_pos:
                    target_pos = dl_path / f"undone_{target_pos.name}"
                shutil.move(str(current_pos), str(target_pos))
                print(f"  {C['G']}←{C['E']} {rel_path} -> {target_pos.name}")
        except:
            continue

    print(f"
{C['B']}Undo Complete!{C['E']}
")

if __name__ == "__main__":
    undo()
