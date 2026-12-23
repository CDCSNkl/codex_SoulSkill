"""Offline tests. Each test uses its own disposable Codex home."""
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO

from install import install, ROOT, ROUTE, SOURCE


class InstallationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.home = Path(directory.name) / "codex"
        self.folder = self.home / "skills/companion"
        self.agents = self.home / "AGENTS.md"
        output = redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def test_dry_run_and_fresh_install(self):
        self.assertEqual(install(self.home, check=True), 5)
        self.assertFalse(self.home.exists())
        self.assertEqual(install(self.home), 5)
        self.assertEqual(install(self.home), 0)
        self.assertEqual(self.agents.read_text(encoding="utf-8").count(ROUTE), 1)
        self.assertEqual(sorted(p.name for p in (self.folder / "memory").iterdir()),
                         ["CORE.md", "RECENT.md"])
        self.assertEqual((self.folder / "references/SOUL.md").read_bytes(),
                         (SOURCE / "references/SOUL.md").read_bytes())

    def test_existing_instructions(self):
        self.home.mkdir()
        old = b"\xef\xbb\xbf# Project\r\n\r\nKeep me."
        self.agents.write_bytes(old)
        install(self.home)
        self.assertTrue(self.agents.read_bytes().startswith(old + b"\r\n\r\n"))
        self.assertEqual(install(self.home), 0)

    def test_keep_local_persona_and_notes(self):
        install(self.home)
        paths = ["references/SOUL.md", "memory/CORE.md", "memory/RECENT.md", "memory/EPISODES.md"]
        for name in paths:
            (self.folder / name).write_bytes(b"Custom content")
        control = self.folder / "SKILL.md"
        previous = control.read_bytes() + b"\nlocal edits\n"
        control.write_bytes(previous)
        with self.assertRaises(ValueError):
            install(self.home)
        self.assertEqual(install(self.home, check=True, update=True), 2)
        self.assertEqual(control.read_bytes(), previous)
        install(self.home, update=True)
        self.assertEqual(control.read_bytes(), (SOURCE / "SKILL.md").read_bytes())
        self.assertEqual(next((self.home / "companion-backups").rglob("SKILL.md")).read_bytes(), previous)
        for name in paths:
            self.assertEqual((self.folder / name).read_bytes(), b"Custom content")

    def test_route_conflict(self):
        self.home.mkdir()
        self.agents.write_bytes(b"- `companion` custom")
        with self.assertRaises(ValueError):
            install(self.home)
        self.assertFalse(self.folder.exists())

    def test_protect_checkout(self):
        with self.assertRaises(ValueError):
            install(ROOT)

    def test_restore_missing_note(self):
        install(self.home)
        (self.folder / "memory/RECENT.md").unlink()
        self.assertEqual(install(self.home), 1)
        self.assertEqual(install(self.home), 0)


if __name__ == "__main__":
    unittest.main()
