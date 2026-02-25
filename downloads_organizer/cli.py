import click
import os
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from .organizer import Organizer
from .undo import Reverter

console = Console()

@click.group(invoke_without_command=True, context_settings={"help_option_names": ['-h', '--help']})
@click.pass_context
def cli(ctx):
    """🚀 Downloads Organizer Pro - Keep your folders clean with ease!"""
    if ctx.invoked_subcommand is None:
        org = Organizer()
        while True:
            console.clear()
            console.print(Panel.fit(
                "DOWNLOADS ORGANIZER PRO [dim]v1.0.0[/dim]\n"
                "[dim]Manage your downloads and reclaim space.[/dim]",
                border_style="cyan"
            ))
            
            choices = {
                "1": "Organize Now",
                "2": "Simulate (Dry Run)",
                "3": "Undo Last Action",
                "4": "View History",
                "5": "Cleanup Duplicates",
                "6": "Edit Configuration",
                "7": "Exit"
            }
            
            for key, value in choices.items():
                console.print(f" [cyan]{key}[/cyan]. {value}")
            
            choice = click.prompt("\nSelection", type=click.Choice(choices.keys()), default="1")
            
            if choice == "1": ctx.invoke(run, dry_run=False)
            elif choice == "2": ctx.invoke(run, dry_run=True)
            elif choice == "3": ctx.invoke(undo)
            elif choice == "4": org.view_history()
            elif choice == "5": org.cleanup_duplicates()
            elif choice == "6": ctx.invoke(config)
            elif choice == "7": 
                console.print("[dim]Exiting...[/dim]")
                break
            
            if choice != "7":
                click.pause("\nPress any key to return to menu...")

@cli.command()
@click.option('-d', '--dry-run', is_flag=True, help='Simulate the process without moving files.')
@click.option('-p', '--path', type=click.Path(exists=True), help='Custom path to organize.')
def run(dry_run, path):
    """Sort files into organized folders."""
    Organizer(dl_path=path).run(dry_run=dry_run)

@cli.command()
def undo():
    """Revert the last organization session."""
    if click.confirm("Are you sure you want to undo the last session?", default=False):
        Reverter().undo()
    else:
        console.print("[yellow]Undo cancelled.[/yellow]")

@cli.command()
def config():
    """Open/Edit the configuration file."""
    default_config_path = Path(__file__).parent / "config.json"
    user_config = Path.home() / ".config" / "downloads-organizer" / "config.json"
    
    if not user_config.exists():
        user_config.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy(default_config_path, user_config)
    
    console.print(f"[bold green]Opening config:[/bold green] {user_config}")
    
    if os.name == 'nt':
        os.startfile(user_config)
    elif os.path.exists('/usr/bin/open'):
        subprocess.call(('open', user_config))
    else:
        try:
            subprocess.call(('xdg-open', user_config))
        except:
            console.print(f"Please edit manually: {user_config}")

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
