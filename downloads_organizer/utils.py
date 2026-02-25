import os
import json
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
