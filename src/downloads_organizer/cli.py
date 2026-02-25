import click
from .organizer import Organizer
from .undo import Reverter
import os
import subprocess
from pathlib import Path
from rich.console import Console
from rich.panel import Panel

console = Console()

@click.group(invoke_without_command=True)
@click.pass_context
def cli(ctx):
    """🚀 Downloads Organizer Pro - Keep your folders clean with ease!"""
    if ctx.invoked_subcommand is None:
        # Tampilkan Welcome Screen jika hanya mengetik 'organize'
        console.print(Panel.fit(
            "[bold blue]Downloads Organizer Pro[/bold blue]\n"
            "[dim]The easiest way to keep your files in order.[/dim]",
            border_style="blue"
        ))
        
        choices = {
            "1": "Run Organizer (Sort my files now)",
            "2": "Simulate (See what will happen first)",
            "3": "Undo (Revert last changes)",
            "4": "Edit Config (Customize categories)",
            "5": "Exit"
        }
        
        for key, value in choices.items():
            console.print(f"[bold cyan]{key}[/bold cyan]. {value}")
        
        choice = click.prompt("\nWhat would you like to do?", type=click.Choice(choices.keys()), default="1")
        
        if choice == "1":
            ctx.invoke(run, dry_run=False)
        elif choice == "2":
            ctx.invoke(run, dry_run=True)
        elif choice == "3":
            ctx.invoke(undo)
        elif choice == "4":
            ctx.invoke(config)
        else:
            console.print("[grey50]Goodbye![/grey50]")

@cli.command()
@click.option('--dry-run', is_flag=True, help='Simulate the organization without moving files.')
@click.option('--path', type=click.Path(exists=True), help='Custom path to organize.')
def run(dry_run, path):
    """Sort files into organized folders."""
    Organizer(dl_path=path).run(dry_run=dry_run)

@cli.command()
def undo():
    """Revert the last organization session."""
    Reverter().undo()

@cli.command()
def config():
    """Open the configuration file for editing."""
    config_path = Path(__file__).parent / "config.json"
    
    # Cek folder config user dulu
    user_config = Path.home() / ".config" / "downloads-organizer" / "config.json"
    if not user_config.exists():
        user_config.parent.mkdir(parents=True, exist_ok=True)
        import shutil
        shutil.copy(config_path, user_config)
    
    console.print(f"[green]Opening configuration at:[/green] {user_config}")
    
    # Buka file sesuai OS
    if os.name == 'nt':  # Windows
        os.startfile(user_config)
    elif os.path.exists('/usr/bin/open'):  # macOS
        subprocess.call(('open', user_config))
    else:  # Linux (atau sistem lain dengan xdg-open)
        try:
            subprocess.call(('xdg-open', user_config))
        except FileNotFoundError:
            console.print(f"[red]Could not open editor automatically. Please edit manually:[/red] {user_config}")

def main():
    cli()

if __name__ == "__main__":
    main()
