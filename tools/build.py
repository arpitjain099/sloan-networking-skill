#!/usr/bin/env python3
"""Build the two distributable forms of the skill.

  dist/sloan-networking.zip          upload to Claude (Settings > Skills)
  paste/sloan-networking-prompt.md   one file to paste into ChatGPT or any chat

Run from the repo root:  python3 tools/build.py
Check only (used by tests and CI):  python3 tools/build.py --check
"""

import argparse
import os
import re
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL_DIR = os.path.join(ROOT, "sloan-networking")
PASTE_PATH = os.path.join(ROOT, "paste", "sloan-networking-prompt.md")
ZIP_PATH = os.path.join(ROOT, "dist", "sloan-networking.zip")

REFERENCES = ["directory.md", "linkedin.md", "messages.md"]
SCRIPTS = ["directory_search.js", "linkedin_today.js"]

PASTE_HEADER = """\
# Sloan Networking (paste version)

You are helping a member of the MIT Sloan community network with fellow Sloanies.
Follow the instructions below for the rest of this conversation. They come from the
sloan-networking skill; everything the skill's files contain is included here.

Differences from the installed skill:

- `scripts/ledger.py` is not included. Skip every step that mentions it. Instead, keep a
  running count of LinkedIn invitations in this conversation and check LinkedIn's own
  pages, as the LinkedIn reference section describes (including the weekly count).
- When the instructions point to a "section below", it is further down in this same
  message. The JavaScript helpers are at the very end. Use them only if you can run
  JavaScript inside a browser tab where the user is logged in; otherwise use the UI
  path or paste mode.

Start by asking the user what kind of people they want to meet and why, unless they
have already said.

---

"""


def read(path):
    with open(path, "r", encoding="utf-8") as fh:
        return fh.read()


def strip_frontmatter(text):
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S)


def demote_headings(text, levels=1):
    # Shift every markdown heading down so the sections nest under the paste file.
    out, in_code = [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"#{1,5} ", line):
            line = "#" * levels + line
        out.append(line)
    return "\n".join(out).strip() + "\n"


SECTION_NAMES = {
    "references/directory.md": "Directory reference",
    "references/linkedin.md": "LinkedIn reference",
    "references/messages.md": "Messages reference",
    "scripts/directory_search.js": "directory_search.js script",
    "scripts/linkedin_today.js": "linkedin_today.js script",
}


def point_to_sections(text):
    # In the paste version, file paths become pointers to sections of the same message.
    for path, name in SECTION_NAMES.items():
        text = text.replace("`%s`" % path, "the **%s** section below" % name)
    return text


def paste_text():
    skill = point_to_sections(strip_frontmatter(read(os.path.join(SKILL_DIR, "SKILL.md"))))
    parts = [PASTE_HEADER, demote_headings(skill)]
    for name in REFERENCES:
        body = point_to_sections(read(os.path.join(SKILL_DIR, "references", name)))
        parts.append("\n---\n\n## %s\n\n" % SECTION_NAMES["references/" + name])
        parts.append(demote_headings(body, 2))
    for name in SCRIPTS:
        body = read(os.path.join(SKILL_DIR, "scripts", name))
        parts.append("\n---\n\n## %s\n\n```js\n%s```\n" % (SECTION_NAMES["scripts/" + name], body))
    return "".join(parts)


def skill_files():
    for base, dirs, files in os.walk(SKILL_DIR):
        dirs[:] = sorted(d for d in dirs if not d.startswith(".") and d not in ("__pycache__", "evals"))
        for name in sorted(files):
            if name.startswith(".") or name.endswith(".pyc"):
                continue
            full = os.path.join(base, name)
            yield full, os.path.relpath(full, ROOT)


def build_zip():
    os.makedirs(os.path.dirname(ZIP_PATH), exist_ok=True)
    with zipfile.ZipFile(ZIP_PATH, "w", zipfile.ZIP_DEFLATED) as zf:
        for full, rel in skill_files():
            info = zipfile.ZipInfo(rel, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = (0o755 if rel.endswith(".py") else 0o644) << 16
            zf.writestr(info, read(full).encode("utf-8"))
    return ZIP_PATH


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true", help="fail if the paste file is stale")
    args = parser.parse_args()

    expected = paste_text()
    if args.check:
        current = read(PASTE_PATH) if os.path.exists(PASTE_PATH) else ""
        if current != expected:
            print("paste/sloan-networking-prompt.md is out of date. Run: python3 tools/build.py")
            return 1
        print("paste file is up to date")
        return 0

    os.makedirs(os.path.dirname(PASTE_PATH), exist_ok=True)
    with open(PASTE_PATH, "w", encoding="utf-8") as fh:
        fh.write(expected)
    print("wrote", os.path.relpath(PASTE_PATH, ROOT))
    print("wrote", os.path.relpath(build_zip(), ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
