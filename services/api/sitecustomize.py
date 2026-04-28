from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
SCHEMAS = ROOT / "packages" / "schemas" / "python"

for path in (ROOT, SCHEMAS):
    text = str(path)
    if text not in sys.path:
        sys.path.insert(0, text)
