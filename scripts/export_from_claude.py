#!/usr/bin/env python3
"""Copy allowlisted skills from Claude's synced cache into the hub's skills/ folder.

Usage: export_from_claude.py <claude_skills_dir> [<extra_dir> ...]
Writes skills/<name>/..., updates manifest.json, prints changed skill names.
Skills not in allowlist.txt are never copied. Nothing is deleted from skills/
unless the skill was removed from allowlist.txt.
"""
import fnmatch, hashlib, json, shutil, sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
SKILLS = HUB / "skills"
MANIFEST = HUB / "manifest.json"
EXCLUDE_FILES = {".DS_Store"}


def allowlist():
    pats, excl = [], []
    for line in (HUB / "allowlist.txt").read_text().splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        (excl if line.startswith("!") else pats).append(line.lstrip("!"))
    return pats, excl


def tree_hash(d: Path) -> str:
    h = hashlib.sha256()
    for f in sorted(p for p in d.rglob("*") if p.is_file()):
        h.update(str(f.relative_to(d)).encode())
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def main(src_dirs):
    pats, excl_paths = allowlist()
    found = {}
    for src in map(Path, src_dirs):
        for sk in src.rglob("SKILL.md"):
            found.setdefault(sk.parent.name, sk.parent)
    wanted = {n: p for n, p in found.items() if any(fnmatch.fnmatch(n, x) for x in pats)}
    old = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    new, changed = {}, []
    SKILLS.mkdir(exist_ok=True)
    for name, src in sorted(wanted.items()):
        dst = SKILLS / name
        if dst.exists():
            shutil.rmtree(dst)
        def ignore(dirpath, names):
            rel = Path(dirpath).relative_to(src.parent)
            return [n for n in names if n in EXCLUDE_FILES
                    or str(rel / n) in excl_paths or n == "__pycache__"]
        shutil.copytree(src, dst, ignore=ignore)
        new[name] = tree_hash(dst)
        if old.get(name) != new[name]:
            changed.append(name)
    for gone in set(old) - set(new):
        still_allowed = any(fnmatch.fnmatch(gone, x) for x in pats)
        if still_allowed and (SKILLS / gone / "SKILL.md").exists():
            new[gone] = old[gone]  # hub-only skill (not in Claude): keep as is
            continue
        shutil.rmtree(SKILLS / gone, ignore_errors=True)
        changed.append(f"-{gone}")
    MANIFEST.write_text(json.dumps(new, indent=2, ensure_ascii=False) + "\n")
    missing = [p for p in pats if "*" not in p and p not in found]
    if missing:
        print("WARN not found in Claude:", ", ".join(missing), file=sys.stderr)
    print("\n".join(changed))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
