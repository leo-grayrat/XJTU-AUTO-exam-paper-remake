from pathlib import Path
import json, subprocess, sys
root = Path(__file__).resolve().parent
mode = sys.argv[1] if len(sys.argv)>1 else "flow"
if mode not in ("flow", "layout"):
    raise SystemExit("Usage: python build.py [flow|layout]")
failed = []
for item in json.loads((root / "manifest.json").read_text(encoding="utf-8")):
    p = root / item["source_directory"]
    print(p.relative_to(root), flush=True)
    result = subprocess.run(["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"{mode}.tex"], cwd=p)
    if result.returncode:
        failed.append(str(p))
if failed:
    print("Failed:", *failed, sep="\n")
    raise SystemExit(1)
