#!/usr/bin/env python3
"""Build per-environment packages from skills/.

dist/chatgpt/<name>.zip   one zip per skill, single top-level folder (ChatGPT upload)
dist/grok/<name>.md       skill flattened into one markdown file (SKILL.md + text references)
dist/grok/ALL_SKILLS.md   index + every skill, for bots that take one instructions file
dist/index.json           name, description, hash — for Ask GPT / Ask Gemini loaders
Gemini CLI uses skills/ directly (gemini skills link), no build needed.
"""
import json, re, shutil, zipfile
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
SKILLS, DIST = HUB / "skills", HUB / "dist"
TEXT = {".md", ".txt", ".csv", ".json", ".yaml", ".yml"}


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip().strip('"')
    return meta


def flatten(d: Path) -> str:
    parts = [(d / "SKILL.md").read_text()]
    for f in sorted(p for p in d.rglob("*") if p.is_file() and p.name != "SKILL.md"):
        if f.suffix in TEXT:
            parts.append(f"\n\n<!-- file: {f.relative_to(d)} -->\n" + f.read_text(errors="ignore"))
        else:
            parts.append(f"\n\n<!-- file not inlined (binary/script): {f.relative_to(d)} -->")
    return "".join(parts)


def main():
    manifest = json.loads((HUB / "manifest.json").read_text())
    shutil.rmtree(DIST, ignore_errors=True)
    (DIST / "chatgpt").mkdir(parents=True)
    (DIST / "grok").mkdir()
    index, bundle = [], ["# Skills\n\nUse the matching skill when a request fits its description.\n"]
    for d in sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").exists()):
        meta = frontmatter((d / "SKILL.md").read_text())
        with zipfile.ZipFile(DIST / "chatgpt" / f"{d.name}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(p for p in d.rglob("*") if p.is_file()):
                z.write(f, Path(d.name) / f.relative_to(d))
        flat = flatten(d)
        (DIST / "grok" / f"{d.name}.md").write_text(flat)
        bundle.append(f"\n\n---\n\n## Skill: {d.name}\n\n{flat}")
        index.append({"name": d.name, "description": meta.get("description", ""),
                      "hash": manifest.get(d.name, "")})
    (DIST / "grok" / "ALL_SKILLS.md").write_text("".join(bundle))
    (DIST / "index.json").write_text(json.dumps(index, indent=2, ensure_ascii=False) + "\n")
    print(f"built {len(index)} skills")


if __name__ == "__main__":
    main()
