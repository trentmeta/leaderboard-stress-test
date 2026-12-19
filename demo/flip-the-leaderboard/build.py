"""Build the standalone demo HTML from the checked-in template and aggregates."""
from pathlib import Path

root = Path(__file__).resolve().parent
shell = (root / "shell.html").read_text(encoding="utf-8")
core = (root / "core.cjs").read_text(encoding="utf-8")
panels = (root / "panels.json").read_text(encoding="utf-8")
output = shell.replace("/*CORE*/", core).replace(
    "/*DATA*/", "const panels = " + panels + ";"
)
target = root / "dist/index.html"
target.parent.mkdir(exist_ok=True)
target.write_text(output, encoding="utf-8")
