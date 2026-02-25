import os
import shutil
import hashlib
import json
from pathlib import Path
from datetime import datetime
from collections import defaultdict
from rich.console import Console
from rich.table import Table
from rich.progress import track
from .utils import get_default_downloads_path, load_config

class Organizer:
    def __init__(self, dl_path=None):
        self.console = Console()
        self.dl_path = Path(dl_path) if dl_path else get_default_downloads_path()
        self.config = load_config()
        self.log_dir = self.dl_path / ".organizer"
        self.log_path = self.log_dir / "history.json"
        self.log_dir.mkdir(exist_ok=True)

    def get_file_hash(self, path):
        """MD5 Hash calculation with error handling."""
        hasher = hashlib.md5()
        try:
            with open(path, 'rb') as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except Exception:
            return None

    def get_size_format(self, b):
        for unit in ["B", "KB", "MB", "GB", "TB"]:
            if b < 1024: return f"{b:.2f} {unit}"
            b /= 1024
        return f"{b:.2f} PB"

    def run(self, dry_run=False):
        ignored = self.config.get("ignored_names", [])
        ignored_prefixes = self.config.get("ignored_prefixes", [])
        categories = self.config.get("categories", {})
        
        # Pre-process categories for O(1) lookup
        ext_to_cat = {}
        for cat, exts in categories.items():
            for ext in exts:
                ext_to_cat[ext.lower()] = cat

        # 1. Initial Scan
        files = [
            f for f in self.dl_path.iterdir() 
            if f.is_file() and f.name not in ignored 
            and not any(f.name.lower().startswith(p) for p in ignored_prefixes)
            and not f.name.startswith('.')
        ]
        
        if not files:
            self.console.print("[yellow]>>> Downloads folder is already clean.[/yellow]")
            return

        status_text = "Simulating" if dry_run else "Organizing"
        self.console.print(f"[bold blue]>>> {status_text.upper()} DOWNLOADS...[/bold blue]\n")
        
        # 2. Group by size for efficient duplicate detection
        size_groups = defaultdict(list)
        for f in files:
            size_groups[f.stat().st_size].append(f)

        session_moves = []
        seen_hashes = {}
        
        for size, file_list in track(size_groups.items(), description="Processing..."):
            for f in sorted(file_list):
                # Optimization: Only hash if there's more than one file of the same size
                f_hash = None
                if len(file_list) > 1:
                    f_hash = self.get_file_hash(f)
                
                if f_hash and f_hash in seen_hashes:
                    main_cat, sub_cat = "Duplicates", "md5_match"
                    label = "DUPLICATE"
                else:
                    if f_hash: seen_hashes[f_hash] = f.name
                    
                    # Optimization: Use O(1) extension lookup
                    ext = f.suffix.lower()
                    main_cat = ext_to_cat.get(ext, "Miscellaneous")
                    sub_cat = ext.replace('.', '') or "no-extension"
                    label = "OPTIMIZED"

                target_dir = self.dl_path / main_cat / sub_cat
                dest = target_dir / f.name
                
                if dest.exists() and not dry_run:
                    dest = target_dir / f"{f.stem}_{int(datetime.now().timestamp())}{f.suffix}"

                try:
                    if not dry_run:
                        target_dir.mkdir(parents=True, exist_ok=True)
                        shutil.move(str(f), str(dest))
                        session_moves.append({
                            "original_name": f.name,
                            "new_path": str(dest.relative_to(self.dl_path)),
                            "label": label
                        })
                    
                    color = "yellow" if label == "DUPLICATE" else "green"
                    self.console.print(f"  [{color}]✔[/{color}] {f.name[:40]:<40} -> {main_cat}/{sub_cat}")
                except Exception as e:
                    self.console.print(f"  [red]✘[/red] {f.name[:40]:<40} [bold red]ERROR: {e}[/bold red]")

        if session_moves and not dry_run:
            self._save_session(session_moves)

        # 3. Final stats
        self._print_summary(categories)
        self.console.print(f"\n[bold green]Success: {status_text} completed.[/bold green]\n")

    def cleanup_duplicates(self):
        """Delete files in the Duplicates folder after confirmation."""
        dup_path = self.dl_path / "Duplicates"
        if not dup_path.exists():
            self.console.print("[yellow]No Duplicates folder found.[/yellow]")
            return

        files = list(dup_path.rglob("*"))
        files = [f for f in files if f.is_file()]
        
        if not files:
            self.console.print("[yellow]Duplicates folder is empty.[/yellow]")
            return

        total_size = sum(f.stat().st_size for f in files)
        self.console.print(f"[bold red]Found {len(files)} duplicate files ({self.get_size_format(total_size)}).[/bold red]")
        
        import click
        if click.confirm(f"Are you sure you want to PERMANENTLY DELETE these files?", default=False):
            with track(files, description="Deleting...") as progress:
                for f in progress:
                    try:
                        f.unlink()
                    except: pass
            self.console.print("[bold green]Cleanup complete! Space reclaimed.[/bold green]")
        else:
            self.console.print("[yellow]Cleanup cancelled.[/yellow]")

    def view_history(self):
        """Show the last 10 organization sessions."""
        if not self.log_path.exists():
            self.console.print("[yellow]No history found.[/yellow]")
            return

        try:
            with open(self.log_path, 'r') as f:
                history = json.load(f)
        except:
            self.console.print("[red]Error reading history.[/red]")
            return

        table = Table(title="Organization History")
        table.add_column("Time", style="cyan")
        table.add_column("Files", justify="right")
        table.add_column("Status", style="green")

        for session in reversed(history):
            table.add_row(
                session.get("timestamp", "N/A")[:16].replace("T", " "),
                str(len(session.get("moves", []))),
                "Completed"
            )
        self.console.print(table)

    def _print_summary(self, categories):
        table = Table(title="\nStorage Utilization by Category")
        table.add_column("Category", style="cyan")
        table.add_column("Size", justify="right", style="magenta")

        found_any = False
        for cat in sorted(list(categories.keys()) + ["Miscellaneous", "Duplicates"]):
            p = self.dl_path / cat
            if p.exists():
                # Faster size calculation
                size = sum(f.stat().st_size for f in p.rglob('*') if f.is_file())
                if size > 0:
                    table.add_row(cat, self.get_size_format(size))
                    found_any = True
        
        if found_any:
            self.console.print(table)

    def _save_session(self, moves):
        history = []
        if self.log_path.exists():
            try:
                with open(self.log_path, 'r') as f:
                    history = json.load(f)
            except: pass
        history.append({"timestamp": datetime.now().isoformat(), "moves": moves})
        with open(self.log_path, 'w') as f:
            json.dump(history[-10:], f, indent=4)
