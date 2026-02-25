import json
import shutil
import os
from pathlib import Path
from rich.console import Console

class Reverter:
    def __init__(self, dl_path=None):
        self.console = Console()
        self.dl_path = self._get_default_downloads_path() if dl_path is None else Path(dl_path)
        self.log_path = self.dl_path / ".organizer" / "history.json"

    def _get_default_downloads_path(self):
        path = Path(os.environ.get('USERPROFILE', Path.home())) / "Downloads"
        return path if path.exists() else Path.home() / "Downloads"

    def undo(self):
        if not self.log_path.exists():
            self.console.print("[bold red]>>> Error: No history found.[/bold red]")
            return

        try:
            with open(self.log_path, 'r') as f:
                history = json.load(f)
        except Exception as e:
            self.console.print(f"[bold red]>>> Error reading history: {e}[/bold red]")
            return

        if not history:
            self.console.print("[yellow]>>> No history to undo.[/yellow]")
            return

        last_session = history.pop()
        moves = last_session.get("moves", [])

        self.console.print(f"[bold blue]>>> REVERTING LAST SESSION ({len(moves)} items)...[/bold blue]")

        # Track folders to potentially clean up later
        folders_to_check = set()

        for move in reversed(moves):
            orig_name = move["original_name"]
            current_rel_path = move["new_path"]
            
            current_pos = self.dl_path / current_rel_path
            target_pos = self.dl_path / orig_name
            
            if current_pos.exists():
                folders_to_check.add(current_pos.parent)
                
                if target_pos.exists() and current_pos != target_pos:
                    target_pos = self.dl_path / f"restored_{target_pos.name}"
                
                try:
                    shutil.move(str(current_pos), str(target_pos))
                    self.console.print(f"  [green]←[/green] {current_rel_path[:35]:<35} [dim]-> RECOVERED[/dim]")
                except Exception as e:
                    self.console.print(f"  [red]![/red] Failed to move {orig_name}: {e}")
            else:
                self.console.print(f"  [red]![/red] File missing: {current_rel_path}")

        # Clean up empty folders
        self._cleanup_empty_folders(folders_to_check)

        with open(self.log_path, 'w') as f:
            json.dump(history, f, indent=4)

        self.console.print("\n[bold green]Rollback completed successfully.[/bold green]\n")

    def _cleanup_empty_folders(self, folders):
        """Recursively remove empty folders created by the organizer."""
        for folder in sorted(list(folders), key=lambda x: len(str(x)), reverse=True):
            try:
                # Check if it's empty and within our managed categories
                if folder.exists() and folder.is_dir() and not any(folder.iterdir()):
                    # Only remove if it's not the Downloads folder itself
                    if folder != self.dl_path:
                        folder.rmdir()
                        # Also check parent
                        if folder.parent != self.dl_path:
                            self._cleanup_empty_folders([folder.parent])
            except Exception:
                continue

def main():
    Reverter().undo()

if __name__ == "__main__":
    main()
