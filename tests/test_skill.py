import os
import re
import shutil
import subprocess
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "sloan-networking")

TEXT_EXT = (".md", ".py", ".js", ".yml", ".yaml", ".txt")
SKIP_DIRS = {".git", "dist", "node_modules", "__pycache__", "demo"}


def text_files():
    for base, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.endswith("-workspace")]
        for name in files:
            if name.endswith(TEXT_EXT):
                yield os.path.join(base, name)


def frontmatter(path):
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    assert m, "SKILL.md has no frontmatter"
    fields = {}
    for line in m.group(1).splitlines():
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields, text


class SkillStructureTest(unittest.TestCase):
    def test_frontmatter(self):
        fields, _ = frontmatter(os.path.join(SKILL, "SKILL.md"))
        self.assertEqual(set(fields), {"name", "description"})
        self.assertRegex(fields["name"], r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(fields["name"]), 64)
        self.assertEqual(fields["name"], os.path.basename(SKILL))
        self.assertLessEqual(len(fields["description"]), 1024)
        self.assertNotRegex(fields["description"], r"[<>]")

    def test_skill_body_is_reasonably_short(self):
        _, text = frontmatter(os.path.join(SKILL, "SKILL.md"))
        self.assertLess(len(text.splitlines()), 500)

    def test_referenced_files_exist(self):
        _, text = frontmatter(os.path.join(SKILL, "SKILL.md"))
        refs = set(re.findall(r"`((?:references|scripts)/[\w.\-]+)", text))
        self.assertTrue(refs)
        for ref in refs:
            self.assertTrue(os.path.exists(os.path.join(SKILL, ref)), ref)

    def test_daily_limit_is_25_everywhere(self):
        _, text = frontmatter(os.path.join(SKILL, "SKILL.md"))
        self.assertIn("25", text)
        with open(os.path.join(SKILL, "scripts", "ledger.py"), encoding="utf-8") as fh:
            self.assertIn("HARD_DAILY_LIMIT = 25", fh.read())

    def test_no_long_dashes(self):
        bad = []
        for path in text_files():
            with open(path, encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    if "\u2014" in line or "\u2013" in line:
                        bad.append("%s:%d" % (os.path.relpath(path, ROOT), n))
        self.assertEqual(bad, [])

    def test_linkedin_note_examples_fit_200_chars(self):
        with open(os.path.join(SKILL, "references", "messages.md"), encoding="utf-8") as fh:
            text = fh.read()
        notes = re.findall(r"```note\n(.*?)\n```", text, re.S)
        self.assertGreaterEqual(len(notes), 3)
        for note in notes:
            self.assertLessEqual(len(note), 200, note)
            self.assertIn("please", note.lower(), note)

    def test_paste_file_is_current(self):
        result = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "build.py"), "--check"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    @unittest.skipUnless(shutil.which("node"), "node not installed")
    def test_js_parses(self):
        for name in ("directory_search.js", "linkedin_today.js"):
            path = os.path.join(SKILL, "scripts", name)
            result = subprocess.run(["node", "--check", path], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, name + ": " + result.stderr)


if __name__ == "__main__":
    unittest.main()
