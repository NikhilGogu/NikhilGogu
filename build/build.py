"""Draws the figures of the profile.

    python build/build.py static              the fixed figures, into assets/
    python build/build.py live --out DIR      the figures that follow GitHub activity

The live figures read the GitHub API with GITHUB_TOKEN, or a saved answer given with --data.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from canfd import can_fd
from canvas import THEMES
from data import fetch
from ferrotensor import ferrotensor
from hero import hero
from ieee import ieee
from measurefirst import measure_first
from qnxmcp import qnx_mcp
from tracestudio import trace_studio

ROOT = Path(__file__).resolve().parent.parent
STATIC = {"ieee": ieee, "trace-studio": trace_studio, "can-fd": can_fd, "qnx-mcp": qnx_mcp, "measure-first": measure_first}


def write(folder: Path, name: str, draw) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for theme in THEMES.values():
        path = folder / f"{name}-{theme.name}.svg"
        path.write_text(draw(theme), encoding="utf-8")
        print(f"{path.relative_to(folder.parent)}  {path.stat().st_size // 1024} KB")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("which", choices=("static", "live"))
    parser.add_argument("--out", type=Path, default=ROOT / "live")
    parser.add_argument("--data", type=Path, help="a saved answer from the API, for drawing offline")
    args = parser.parse_args()

    if args.which == "static":
        for name, draw in STATIC.items():
            write(ROOT / "assets", name, draw)
        return

    data = json.loads(args.data.read_text(encoding="utf-8")) if args.data else fetch()
    days = [d for week in data["weeks"] for d in week]
    stats = {
        "contributions": sum(d["count"] for d in days),
        "active_days": sum(1 for d in days if d["count"]),
        "merged_prs": data["merged_prs"],
        "updated": data["updated"],
    }
    write(args.out, "hero", lambda theme: hero(theme, data["weeks"], stats))
    write(args.out, "ferrotensor", lambda theme: ferrotensor(theme, data["upstream_prs"], data["upstream_total"], data["updated"]))


if __name__ == "__main__":
    main()
