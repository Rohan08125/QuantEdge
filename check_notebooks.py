"""Run notebook Python cells offline in isolated namespaces without launching a browser."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
paths = sorted(Path("notebooks").glob("*.ipynb"))
assert len(paths)==10
for path in paths:
    print(path,flush=True)
    namespace = {"__name__":"__main__"}
    for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
        if cell["cell_type"]=="code":
            exec(compile(cell["source"],str(path),"exec"),namespace)
