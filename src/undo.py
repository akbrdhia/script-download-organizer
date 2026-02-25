import os
import shutil
from pathlib import Path

C = {'B': '\033[1m', 'G': '\033[32m', 'R': '\033[31m', 'Y': '\033[33m', 'E': '\033[0m'}

def undo():
    dl_path = Path(os.environ.get('USERPROFILE', Path.home())) / "Downloads"
    log_path = dl_path / ".organizer" / "organize.log"
    
    if not log_path.exists():
        print(f"{C['R']}>>> Critical Error: Migration log not found.{C['E']}")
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
        if in_session and ("OPTIMIZED:" in line or "DUPLICATE:" in line):
            last_session.append(line.strip())

    if not last_session:
        print(f"{C['Y']}>>> No recoverable data found in the last session.{C['E']}")
        return

    print(f"{C['B']}>>> REVERTING LAST OPTIMIZATION ({len(last_session)} items)...{C['E']}")

    for entry in last_session:
        try:
            # Format: LABEL: original_name -> rel_path
            label, paths = entry.split(": ")
            orig_name, rel_path = paths.split(" -> ")
            
            current_pos = dl_path / rel_path
            target_pos = dl_path / orig_name
            
            if current_pos.exists():
                if target_pos.exists() and current_pos != target_pos:
                    target_pos = dl_path / f"restored_{target_pos.name}"
                
                shutil.move(str(current_pos), str(target_pos))
                print(f"  {C['G']}←{C['E']} {rel_path[:35]:<35} -> RECOVERED")
            else:
                print(f"  {C['R']}!{C['E']} File missing: {rel_path}")
        except:
            continue

    print(f"\n{C['B']}Rollback completed successfully.{C['E']}\n")

if __name__ == "__main__":
    undo()
