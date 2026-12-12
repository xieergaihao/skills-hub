#!/usr/bin/env python3
"""Block the push if skills/ contains secrets or company-internal markers.

Exit 1 with a list of hits. Add an exception per line with  # leak-ok
"""
import re, sys
from pathlib import Path

HUB = Path(__file__).resolve().parent.parent
RULES = {
    "api key / token": r"(sk-[A-Za-z0-9_-]{20,}|xox[bpas]-[A-Za-z0-9-]{10,}|ghp_[A-Za-z0-9]{30,}|AIza[0-9A-Za-z_-]{30,})",
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY-----",
    "slack channel/user id": r"\b[CUG]0[A-Z0-9]{8,}\b",
    "joom internal host": r"\b[a-z0-9.-]*joom\.(it|ai)\b",
    "email": r"\b[\w.+-]+@(joom\.com|[\w-]+\.joom\.\w+)\b",
}


def main():
    hits = []
    for f in sorted((HUB / "skills").rglob("*")):
        if not f.is_file() or f.suffix in {".png", ".jpg", ".zip", ".pdf"}:
            continue
        try:
            text = f.read_text(errors="ignore")
        except Exception:
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if "leak-ok" in line:
                continue
            for name, rx in RULES.items():
                if re.search(rx, line):
                    hits.append(f"{f.relative_to(HUB)}:{i}  [{name}]  {line.strip()[:100]}")
    if hits:
        print("LEAK CHECK FAILED:\n" + "\n".join(hits))
        sys.exit(1)
    print("leak check ok")


if __name__ == "__main__":
    main()
