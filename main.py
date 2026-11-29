"""Run Noor from the project root: python main.py."""

import subprocess
import sys
from pathlib import Path


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    venv_python = root / ".venv-nur" / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
    python = str(venv_python) if venv_python.is_file() else sys.executable
    args = sys.argv[1:] or ["--menu"]
    raise SystemExit(subprocess.call([python, str(root / "src" / "play_nur.py"), *args]))
