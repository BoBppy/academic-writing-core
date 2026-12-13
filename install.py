#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Install academic-writing-core into supported AI coding agent skill directories.

Usage:
  python3 install.py --list                      # Show target paths and install status
  python3 install.py antigravity claude          # Install globally for selected agents
  python3 install.py all                         # Install globally for all supported agents
  python3 install.py claude --project DIR        # Install into a specific project workspace
  python3 install.py all --dry-run
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

SKILL_NAME = "academic-writing-core"
SOURCE = Path(__file__).resolve().parent / SKILL_NAME
HOME = Path.home()

TARGETS = {
    "antigravity": (HOME / ".gemini" / "config" / "skills", Path(".agents") / "skills"),
    "claude": (HOME / ".claude" / "skills", Path(".claude") / "skills"),
    "codex": (HOME / ".codex" / "skills", Path(".codex") / "skills"),
    "opencode": (HOME / ".config" / "opencode" / "skills", Path(".opencode") / "skills"),
}
IGNORE = shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store")


def destination(agent: str, project: Path | None) -> Path:
    user_dir, project_dir = TARGETS[agent]
    return (project / project_dir if project else user_dir) / SKILL_NAME


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=f"Install {SKILL_NAME} skill")
    parser.add_argument("agents", nargs="*", help=f"{' / '.join(TARGETS)} / all")
    parser.add_argument("--project", type=Path, help="Install into a project directory instead of global user directory")
    parser.add_argument("--list", action="store_true", help="List target paths and installation status")
    parser.add_argument("--dry-run", action="store_true", help="Preview targets without copying files")
    args = parser.parse_args()

    if not (SOURCE / "SKILL.md").exists():
        sys.exit(f"Missing skill entrypoint: {SOURCE / 'SKILL.md'}")
    agents = list(TARGETS) if args.list or "all" in args.agents else args.agents
    unknown = [a for a in agents if a not in TARGETS]
    if unknown or not agents:
        parser.error(f"Specify target agent(s): {', '.join(TARGETS)} or all" + (f" (unknown: {unknown})" if unknown else ""))

    for agent in agents:
        dest = destination(agent, args.project)
        state = "installed" if (dest / "SKILL.md").exists() else "not installed"
        if args.list:
            print(f"{agent:12s} {state:14s} {dest}")
            continue
        print(f"{agent:12s} -> {dest}" + ("  (dry-run)" if args.dry_run else ""))
        if args.dry_run:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.exists():
            shutil.rmtree(dest)
        shutil.copytree(SOURCE, dest, ignore=IGNORE)


if __name__ == "__main__":
    main()
