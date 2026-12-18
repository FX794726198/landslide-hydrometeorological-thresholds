"""Generate all figures supported by the included aggregate data."""
from pathlib import Path
import os
import subprocess
import sys

root = Path(__file__).resolve().parent
for number in ("01_02", "04", "05", "06", "07", "08", "09", "15"):
    subprocess.run([sys.executable, root / f"fig{number}.py"],
                   env=dict(os.environ, MPLBACKEND="Agg"), check=True)
print("Figures saved in", root / "output")
