#!/bin/bash
# Move to script directory and run
SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )"
python3 "$SCRIPT_DIR/src/organize.py"
read -n 1 -s -r -p "Press any key to close..."
