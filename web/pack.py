#!/usr/bin/env python3
"""Bundle the Gno packages into web/packages.json for the deploy page.

Run from the repository root after changing any file under p/ or r/:

    python3 web/pack.py

The chain requires the files of a package to be sorted by name, so they are
sorted here once and the page sends them as they are.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACKAGES = [
    ("rules", ROOT / "p" / "dokimi"),
    ("registry", ROOT / "r" / "dokimi"),
    ("example", ROOT / "r" / "backed"),
]


def bundle(folder: pathlib.Path) -> dict:
    files = sorted(
        (f for f in folder.iterdir() if f.suffix == ".gno" or f.name == "gnomod.toml"),
        key=lambda f: f.name.encode(),
    )
    gnomod = (folder / "gnomod.toml").read_text()
    path = re.search(r'^module\s*=\s*"([^"]+)"', gnomod, re.M).group(1)
    source = next(f for f in files if f.suffix == ".gno").read_text()
    name = re.search(r"^package\s+(\w+)", source, re.M).group(1)
    return {
        "name": name,
        "path": path,
        "files": [{"name": f.name, "body": f.read_text()} for f in files],
    }


def main() -> None:
    out = {key: bundle(folder) for key, folder in PACKAGES}
    target = ROOT / "web" / "packages.json"
    target.write_text(json.dumps(out, indent=1) + "\n")
    for key, pkg in out.items():
        size = sum(len(f["body"].encode()) for f in pkg["files"])
        print(f"{key}: {pkg['path']} ({len(pkg['files'])} files, {size:,} bytes)")


if __name__ == "__main__":
    main()
