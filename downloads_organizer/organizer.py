import os
import shutil
import hashlib
import json
import click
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
        self.max_depth = self.config.get("max_depth", 10)

    def _get_files(self, current_path, current_depth=0):
        """Recursively get files up to max_depth."""
        if current_depth > self.max_depth:
            return []

        files = []
        ignored = self.config.get("ignored_names", [])
        ignored_prefixes = self.config.get("ignored_prefixes", [])
        system_folders = ["Archive", "Duplicates", ".organizer", ".git", "venv", "__pycache__"]

        try:
            for item in current_path.iterdir():
                if item.name.startswith('.') or item.name in ignored:
                    continue
                if any(item.name.lower().startswith(p) for p in ignored_prefixes):
                    continue

                if item.is_file():
                    files.append(item)
                elif item.is_dir() and item.name not in system_folders:
                    files.extend(self._get_files(item, current_depth + 1))
        except PermissionError:
            pass
        return files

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

        # 1. Initial Scan (Root folder only for Run)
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
                            "original_name": str(f.relative_to(self.dl_path)),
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

    def scan_duplicates(self):
        """Scan all folders and find duplicate files across the directory tree."""
        self.console.print(f"\n[bold blue]>>> SCANNING FOR DUPLICATES (Depth: {self.max_depth})...[/bold blue]")
        
        files = self._get_files(self.dl_path)
        if not files:
            self.console.print("[yellow]No files found to scan.[/yellow]")
            return

        # Group by size first (fast)
        size_groups = defaultdict(list)
        for f in files:
            try:
                size_groups[f.stat().st_size].append(f)
            except: pass
            
        duplicates = defaultdict(list)
        potential_groups = [paths for paths in size_groups.values() if len(paths) > 1]
        
        if not potential_groups:
            self.console.print("[green]No duplicates found![/green]")
            return

        with self.console.status("[bold green]Calculating hashes...") as status:
            for paths in potential_groups:
                hashes = defaultdict(list)
                for p in paths:
                    h = self.get_file_hash(p)
                    if h:
                        hashes[h].append(p)
                
                for h, p_list in hashes.items():
                    if len(p_list) > 1:
                        duplicates[h].extend(p_list)

        if not duplicates:
            self.console.print("[green]No duplicates found![/green]")
            return

        table = Table(title="Duplicate Files Found Across Folders")
        table.add_column("File Name", style="cyan")
        table.add_column("Size", justify="right", style="magenta")
        table.add_column("Count", justify="center")
        table.add_column("Locations", style="dim")

        total_saved_space = 0
        for h, paths in sorted(duplicates.items(), key=lambda x: x[1][0].stat().st_size, reverse=True):
            size = paths[0].stat().st_size
            total_saved_space += size * (len(paths) - 1)
            
            # Show relative paths
            rel_paths = [str(p.relative_to(self.dl_path)) for p in paths]
            table.add_row(
                paths[0].name[:30],
                self.get_size_format(size),
                str(len(paths)),
                "\n".join(rel_paths)
            )

        self.console.print(table)
        self.console.print(f"\n[bold yellow]Total potential space to reclaim: {self.get_size_format(total_saved_space)}[/bold yellow]")
        
        if click.confirm("\nDo you want to move these duplicates to the 'Duplicates/' folder now?", default=False):
            session_moves = []
            duplicate_dir = self.dl_path / "Duplicates" / "scanned"
            
            for h, paths in track(duplicates.items(), description="Moving duplicates..."):
                # We keep the first one (original) and move the rest
                for f in paths[1:]:
                    try:
                        duplicate_dir.mkdir(parents=True, exist_ok=True)
                        dest = duplicate_dir / f.name
                        
                        if dest.exists():
                            dest = duplicate_dir / f"{f.stem}_{int(datetime.now().timestamp())}{f.suffix}"
                        
                        shutil.move(str(f), str(dest))
                        session_moves.append({
                            "original_name": str(f.relative_to(self.dl_path)),
                            "new_path": str(dest.relative_to(self.dl_path)),
                            "label": "DUPLICATE_SCAN"
                        })
                    except Exception as e:
                        self.console.print(f"[red]Error moving {f.name}: {e}[/red]")
            
            if session_moves:
                self._save_session(session_moves)
                self.console.print(f"[bold green]Successfully moved {len(session_moves)} duplicate files.[/bold green]")
        else:
            self.console.print("[dim]Duplicates left in their original locations.[/dim]")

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
        
        if click.confirm(f"Are you sure you want to PERMANENTLY DELETE these files?", default=False):
            for f in track(files, description="Deleting..."):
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
        extra_cats = ["Miscellaneous", "Duplicates", "Archive"]
        for cat in sorted(list(categories.keys()) + extra_cats):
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

    def show_insights(self, analysis_type="all"):
        """Analyze storage and show detailed insights."""
        self.console.print("\n[bold blue]>>> ANALYZING STORAGE INSIGHTS...[/bold blue]")
        
        all_files = []
        for p in self.dl_path.rglob('*'):
            if p.is_file() and not p.name.startswith('.') and ".organizer" not in p.parts:
                try:
                    all_files.append({
                        "name": p.name,
                        "size": p.stat().st_size,
                        "path": p.relative_to(self.dl_path),
                        "suffix": p.suffix.lower() or "no-extension",
                        "top_folder": p.relative_to(self.dl_path).parts[0] if len(p.relative_to(self.dl_path).parts) > 1 else "Root"
                    })
                except: pass

        if not all_files:
            self.console.print("[yellow]No files found to analyze.[/yellow]")
            return

        total_size = sum(f['size'] for f in all_files)
        
        # Table 1: General Stats
        if analysis_type in ["all", "summary"]:
            stats_table = Table(title="General Statistics")
            stats_table.add_column("Metric", style="cyan")
            stats_table.add_column("Value", style="magenta")
            stats_table.add_row("Total Files Found", str(len(all_files)))
            stats_table.add_row("Total Space Used", self.get_size_format(total_size))
            self.console.print(stats_table)

        # Table 2: Top 10 Largest Files
        if analysis_type in ["all", "top"]:
            top_files = sorted(all_files, key=lambda x: x['size'], reverse=True)[:10]
            file_table = Table(title="Top 10 Largest Files")
            file_table.add_column("Rank", justify="center")
            file_table.add_column("File Name", style="green")
            file_table.add_column("Size", justify="right", style="magenta")
            file_table.add_column("Location", style="dim")

            for i, f in enumerate(top_files, 1):
                file_table.add_row(
                    str(i),
                    f['name'][:40],
                    self.get_size_format(f['size']),
                    str(f['path'].parent)
                )
            self.console.print(file_table)

        # Table 3: Size by Top Folder
        if analysis_type in ["all", "folders"]:
            folder_stats = defaultdict(lambda: {"size": 0, "count": 0})
            for f in all_files:
                folder_stats[f['top_folder']]["size"] += f['size']
                folder_stats[f['top_folder']]["count"] += 1
            
            folder_table = Table(title="Storage Distribution by Folder")
            folder_table.add_column("Folder", style="cyan")
            folder_table.add_column("Files", justify="right")
            folder_table.add_column("Total Size", justify="right", style="magenta")
            folder_table.add_column("% Space", justify="right", style="dim")

            for folder, data in sorted(folder_stats.items(), key=lambda x: x[1]['size'], reverse=True):
                percent = (data['size'] / total_size) * 100 if total_size > 0 else 0
                folder_table.add_row(
                    folder,
                    str(data['count']),
                    self.get_size_format(data['size']),
                    f"{percent:.1f}%"
                )
            self.console.print(folder_table)

        # Table 4: Size by File Type
        if analysis_type in ["all", "types"]:
            type_stats = defaultdict(lambda: {"size": 0, "count": 0})
            for f in all_files:
                type_stats[f['suffix']]["size"] += f['size']
                type_stats[f['suffix']]["count"] += 1
            
            type_table = Table(title="Storage Distribution by File Type")
            type_table.add_column("Extension", style="cyan")
            type_table.add_column("Files", justify="right")
            type_table.add_column("Total Size", justify="right", style="magenta")

            for ext, data in sorted(type_stats.items(), key=lambda x: x[1]['size'], reverse=True)[:15]:
                type_table.add_row(
                    ext,
                    str(data['count']),
                    self.get_size_format(data['size'])
                )
            self.console.print(type_table)

    def archive_old_files(self, days=30):
        """Move files older than X days to an Archive folder."""
        self.console.print(f"\n[bold blue]>>> SCANNING FOR FILES OLDER THAN {days} DAYS...[/bold blue]")
        
        archive_path = self.dl_path / "Archive"
        now = datetime.now().timestamp()
        seconds_threshold = days * 24 * 60 * 60
        
        files_to_archive = []
        # We only archive files in the root downloads folder or categorized folders, 
        # but NOT files already in Archive or history.
        for p in self.dl_path.rglob('*'):
            if p.is_file() and not p.name.startswith('.') and "Archive" not in p.parts and ".organizer" not in p.parts:
                try:
                    file_age = now - p.stat().st_mtime
                    if file_age > seconds_threshold:
                        files_to_archive.append(p)
                except: pass

        if not files_to_archive:
            self.console.print(f"[yellow]No files older than {days} days found.[/yellow]")
            return

        self.console.print(f"[yellow]Found {len(files_to_archive)} files to archive.[/yellow]")
        if not click.confirm(f"Move these files to '{archive_path.name}/'?"):
            return

        session_moves = []
        for f in track(files_to_archive, description="Archiving..."):
            try:
                # Keep original category structure inside Archive if possible
                rel_path = f.relative_to(self.dl_path)
                dest = archive_path / rel_path
                dest.parent.mkdir(parents=True, exist_ok=True)
                
                if dest.exists():
                    dest = dest.parent / f"{f.stem}_{int(datetime.now().timestamp())}{f.suffix}"
                
                shutil.move(str(f), str(dest))
                session_moves.append({
                    "original_name": str(rel_path),
                    "new_path": str(dest.relative_to(self.dl_path)),
                    "label": "ARCHIVE"
                })
            except Exception as e:
                self.console.print(f"[red]Error moving {f.name}: {e}[/red]")

        if session_moves:
            self._save_session(session_moves)
            self.console.print(f"[bold green]Successfully archived {len(session_moves)} files.[/bold green]")

    def get_status(self):
        """Show the current state of the Downloads folder."""
        ignored = self.config.get("ignored_names", [])
        ignored_prefixes = self.config.get("ignored_prefixes", [])
        
        # Files in the root that need organizing
        pending_files = [
            f for f in self.dl_path.iterdir() 
            if f.is_file() and f.name not in ignored 
            and not any(f.name.lower().startswith(p) for p in ignored_prefixes)
            and not f.name.startswith('.')
        ]

        self.console.print("\n[bold cyan]>>> DOWNLOADS STATUS[/bold cyan]")
        
        if not pending_files:
            self.console.print("[green]Your Downloads folder is clean. Everything is organized![/green]")
        else:
            total_pending_size = sum(f.stat().st_size for f in pending_files)
            self.console.print(f"[yellow]Found {len(pending_files)} files ({self.get_size_format(total_pending_size)}) in root folder.[/yellow]")
            
            # Show top 5 pending files
            for f in sorted(pending_files, key=lambda x: x.stat().st_size, reverse=True)[:5]:
                self.console.print(f"  [dim]• {f.name} ({self.get_size_format(f.stat().st_size)})[/dim]")
            
            if len(pending_files) > 5:
                self.console.print(f"  [dim]... and {len(pending_files)-5} more.[/dim]")
            
            self.console.print("\n[dim]Run 'organize' or select option 1 to sort them.[/dim]")

        # Show last session summary if exists
        if self.log_path.exists():
            try:
                with open(self.log_path, 'r') as f:
                    history = json.load(f)
                    if history:
                        last = history[-1]
                        self.console.print(f"\n[bold]Last session:[/bold] {last['timestamp'][:16].replace('T', ' ')}")
                        self.console.print(f"[dim]Moved {len(last['moves'])} files.[/dim]")
            except: pass
