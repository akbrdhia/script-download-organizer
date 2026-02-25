import os
import json
import subprocess
from pathlib import Path

def get_default_downloads_path():
    """Detects the default Downloads folder across different OS."""
    path = Path(os.environ.get('USERPROFILE', Path.home())) / "Downloads"
    return path if path.exists() else Path.home() / "Downloads"

def load_config():
    """Loads configuration from user directory or fallback to default."""
    user_config = Path.home() / ".config" / "downloads-organizer" / "config.json"
    if user_config.exists():
        try:
            with open(user_config, 'r') as f:
                return json.load(f)
        except json.JSONDecodeError:
            pass
    
    default_config = Path(__file__).parent / "config.json"
    if default_config.exists():
        with open(default_config, 'r') as f:
            return json.load(f)
            
    return {"categories": {}, "ignored_names": [], "ignored_prefixes": []}

def get_version():
    """Reads the version from pyproject.toml."""
    try:
        toml_path = Path(__file__).parent.parent / "pyproject.toml"
        if toml_path.exists():
            with open(toml_path, 'r') as f:
                for line in f:
                    if "version =" in line:
                        return line.split('=')[1].strip().replace('"', '').replace("'", "")
    except:
        pass
    return "1.0.0"

def check_for_updates():
    """Checks if there's a new version available on GitHub."""
    repo_path = Path(__file__).parent.parent
    if not (repo_path / ".git").exists():
        return "not_a_git_repo"

    try:
        # Fetch latest changes from remote
        subprocess.run(["git", "fetch"], cwd=repo_path, check=True, capture_output=True)
        
        # Compare local HEAD with remote HEAD
        local_hash = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo_path).decode().strip()
        remote_hash = subprocess.check_output(["git", "rev-parse", "@{u}"], cwd=repo_path).decode().strip()
        
        if local_hash != remote_hash:
            return "update_available"
        return "up_to_date"
    except Exception:
        return "error"
