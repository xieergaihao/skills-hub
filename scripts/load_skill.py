#!/usr/bin/env python3
"""Return a skill's full text for tools that call other models (Ask GPT, Ask Gemini).

Usage:  load_skill.py <name>        -> prints the flattened skill
        load_skill.py --list        -> prints name: description
Reads from a local clone of the hub (default ~/skills-hub, override SKILLS_HUB).
In the tool: prepend the output to the system prompt when the caller passes skill=<name>.
"""
import json, os, sys
from pathlib import Path

HUB = Path(os.environ.get("SKILLS_HUB", Path.home() / "skills-hub"))

if len(sys.argv) != 2:
    sys.exit(__doc__)
if sys.argv[1] == "--list":
    for s in json.loads((HUB / "dist" / "index.json").read_text()):
        print(f"{s['name']}: {s['description'][:120]}")
else:
    f = HUB / "dist" / "grok" / f"{sys.argv[1]}.md"
    if not f.exists():
        sys.exit(f"skill not found: {sys.argv[1]}")
    print(f.read_text())
