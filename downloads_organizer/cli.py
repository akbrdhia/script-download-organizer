import click
import os
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from .organizer import Organizer
from .undo import Reverter
from .utils import check_for_updates, get_version

console = Console()

@click.group(invoke_without_command=True, context_settings={"help_option_names": ['-h', '--help']})
@click.pass_context
def cli(ctx):
    """🚀 Downloads Organizer Pro - Keep your folders clean with ease!"""
    if ctx.invoked_subcommand is None:
        org = Organizer()
        version = get_version()
        while True:
            console.clear()
            console.print(Panel.fit(
                f"Script-Download-Organizer [dim]v{version}[/dim]\n"
                "[dim]Manage your downloads folder and reclaim space.[/dim]",
                border_style="cyan"
            ))
            
            choices = {
                "1": "Run (Organize Files)",
                "2": "Status (Check Folder)",
                "3": "Dry Run (Simulate)",
                "4": "Log (View History)",
                "5": "Undo (Last Session)",
                "6": "Duplicates (Scan/Clean)",
                "7": "Analyze (Storage Insights)",
                "8": "Archive (Move Old Files)",
                "9": "Config (Settings)",
                "u": "Update (Check for Updates)",
                "0": "Exit"
            }
            
            for key, value in choices.items():
                if key == "u":
                    console.print(f" [cyan]{key}[/cyan]. {value}")
                else:
                    console.print(f" [cyan]{key}[/cyan]. {value}")
            
            choice = click.prompt("\nSelection", type=click.Choice(list(choices.keys())), default="1")
            
            if choice == "1": ctx.invoke(run, dry_run=False)
            elif choice == "2": ctx.invoke(status)
            elif choice == "3": ctx.invoke(run, dry_run=True)
            elif choice == "4": ctx.invoke(log)
            elif choice == "5": ctx.invoke(undo)
            elif choice == "6": ctx.invoke(clean)
            elif choice == "7": ctx.invoke(insights)
            elif choice == "8":
                days = click.prompt("Archive files older than how many days?", type=int, default=30)
                ctx.invoke(archive, days=days)
            elif choice == "9": ctx.invoke(config)
            elif choice == "u": ctx.invoke(update)
            elif choice == "0": 
                console.print("[dim]Exiting...[/dim]")
                break
            
            if choice != "0":
                click.pause("\nPress any key to return to menu...")

@cli.command()
@click.option('-d', '--dry-run', is_flag=True, help='Simulate the process without moving files.')
@click.option('-p', '--path', type=click.Path(exists=True), default=None, help='Custom path to organize.')
def run(dry_run, path):
    """Sort files into organized folders."""
    Organizer(dl_path=path).run(dry_run=dry_run)

@cli.command()
def status():
    """Show the current state of the Downloads folder."""
    Organizer().get_status()

@cli.command()
def undo():
    """Revert the last organization session."""
    if click.confirm("Are you sure you want to undo the last session?", default=False):
        Reverter().undo()
    else:
        console.print("[yellow]Undo cancelled.[/yellow]")

@cli.command()
def log():
    """Show organization history."""
    Organizer().view_history()

@cli.command()
def clean():
    """Manage duplicate files."""
    console.print("\n[bold cyan]Select Duplicate Management Option:[/bold cyan]")
    console.print(" 1. Scan for Duplicates (Across Folders)")
    console.print(" 2. Clean Duplicates (Delete Permanent)")
    
    choice = click.prompt("Selection", type=click.Choice(["1", "2"]), default="1")
    
    if choice == "1":
        Organizer().scan_duplicates()
    else:
        Organizer().cleanup_duplicates()

@cli.command()
def insights():
    """Analyze storage with detailed insights."""
    console.print("\n[bold cyan]Select Analysis Type:[/bold cyan]")
    console.print(" 1. Top Largest Files")
    console.print(" 2. Folder Size Distribution")
    console.print(" 3. File Type Distribution")
    console.print(" 4. Summary (Global)")
    console.print(" 5. Full Report (Everything)")
    
    choice = click.prompt("Selection", type=click.Choice(["1", "2", "3", "4", "5"]), default="5")
    
    analysis_map = {
        "1": "top",
        "2": "folders",
        "3": "types",
        "4": "summary",
        "5": "all"
    }
    
    Organizer().show_insights(analysis_type=analysis_map[choice])

@cli.command()
@click.option('--days', default=30, help='Archive files older than this many days.')
def archive(days):
    """Move old files to Archive folder."""
    Organizer().archive_old_files(days=days)

@cli.command()
def update():
    """Check for updates and pull if available."""
    console.print("[bold blue]>>> CHECKING FOR UPDATES...[/bold blue]")
    status = check_for_updates()
    
    if status == "up_to_date":
        console.print("[green]You are already using the latest version.[/green]")
    elif status == "update_available":
        if click.confirm("[yellow]A new update is available! Do you want to pull and sync everything?[/yellow]"):
            try:
                repo_path = Path(__file__).parent.parent
                # 1. Pull code terbaru
                subprocess.run(["git", "pull"], cwd=repo_path, check=True)
                
                # 2. Sync dependencies (Full Sync seperti install.sh)
                console.print("[dim]Syncing dependencies...[/dim]")
                # Mencari path venv/bin/pip relatif terhadap repo_path
                pip_exe = repo_path / "venv" / "bin" / "pip"
                if not pip_exe.exists(): # Fallback untuk windows
                    pip_exe = repo_path / "venv" / "Scripts" / "pip.exe"
                
                if pip_exe.exists():
                    subprocess.run([str(pip_exe), "install", "-e", "."], cwd=repo_path, check=True, capture_output=True)
                
                console.print("[bold green]Update & Sync successful! Please restart the application.[/bold green]")
            except Exception as e:
                console.print(f"[bold red]Update failed: {e}[/bold red]")
    elif status == "not_a_git_repo":
        console.print("[dim]Note: Application was not installed via Git. Cannot auto-update.[/dim]")
    else:
        console.print("[red]Could not connect to GitHub to check for updates.[/red]")

@cli.command()
def config():
    """Open/Edit the configuration file."""
    default_config_path = Path(__file__).parent / "config.json"
    user_config = Path.home() / ".config" / "downloads-organizer" / "config.json"
    
    if not user_config.exists():
        user_config.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy(default_config_path, user_config)
    
    console.print(f"[green]Config path:[/green] {user_config}")
    
    # Try to use system editor first
    editor = os.environ.get('EDITOR') or os.environ.get('VISUAL')
    
    try:
        if editor:
            subprocess.call([editor, str(user_config)])
        elif os.name == 'nt':
            os.startfile(user_config)
        elif os.path.exists('/usr/bin/nano'):
            subprocess.call(['nano', str(user_config)])
        else:
            # Fallback to xdg-open/open but catch errors
            if os.path.exists('/usr/bin/open'):
                subprocess.call(['open', str(user_config)])
            else:
                subprocess.call(['xdg-open', str(user_config)], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    except Exception:
        console.print(f"\n[yellow]Could not open editor automatically.[/yellow]")
        console.print(f"Please edit manually: [bold]nano {user_config}[/bold]")

@cli.command(name="help")
@click.pass_context
def help_command(ctx):
    """Show help information."""
    # Ambil context parent (group) untuk nampilin help-nya
    console.print(ctx.parent.get_help())

def main():
    cli()

if __name__ == "__main__":
    main()
