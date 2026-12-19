"""Optional recovery of the original file if the bundled CSV is missing."""
from pathlib import Path
import hashlib,urllib.request
target=Path("inputs/asos.csv")
expected=Path("input.sha256").read_text().split()[0]
if target.exists():
    if hashlib.sha256(target.read_bytes()).hexdigest()!=expected:
        raise SystemExit("Local input has a different hash. Preserving it for inspection.")
    print("Bundled OSF input verified.")
else:
    with urllib.request.urlopen("https://osf.io/download/hq8sc/",timeout=90) as r:
        content=r.read()
    if hashlib.sha256(content).hexdigest()!=expected:
        raise SystemExit("OSF response differs from the analyzed archive. No file written.")
    target.parent.mkdir(exist_ok=True)
    target.write_bytes(content)
