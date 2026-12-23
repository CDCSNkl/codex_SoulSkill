"""Exercise the installed adapter using synthetic IDs and temporary notes."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from uuid import uuid4

from install import install


class CompactTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name) / "临时 home"
        self.script = self.home / "skills/companion/compact.py"
        self.sid = str(uuid4())
        output = redirect_stdout(StringIO())
        output.__enter__()
        self.addCleanup(output.__exit__, None, None, None)

    def invoke(self, *args, payload=b"", sid=None, check=True):
        env = dict(os.environ, CODEX_THREAD_ID=self.sid if sid is None else sid)
        return subprocess.run([sys.executable, "-I", str(self.script), *args],
                              env=env, input=payload, capture_output=True, check=check)

    def event(self, **kw):
        data = dict(session_id=self.sid, source="compact", hook_event_name="SessionStart")
        data.update(kw)
        return self.invoke(payload=json.dumps(data).encode()).stdout

    def test_opt_in_and_upgrade(self):
        install(self.home)
        self.assertFalse(self.script.exists())
        install(self.home, compact=True, check=True, update=True)
        self.assertFalse(self.script.exists())
        install(self.home, compact=True, update=True)
        self.assertEqual(install(self.home), 0)
        self.assertFalse((self.home / "hooks.json").exists())
        self.assertFalse((self.home / "config.toml").exists())
        cfg = json.loads(self.invoke("config").stdout)["hooks"]
        self.assertEqual(set(cfg), {"SessionStart"})
        self.assertEqual(cfg["SessionStart"][0]["matcher"], "^compact$")
        self.script.write_text("# locally modified")
        with self.assertRaises(ValueError):
            install(self.home, compact=True, update=True)

    def test_only_the_registered_root(self):
        install(self.home, compact=True)
        self.assertEqual(self.event(), b"")
        self.invoke("on")
        self.invoke("on")
        self.assertEqual(self.event(session_id=str(uuid4())), b"")
        self.assertEqual(self.event(agent_id="child"), b"")
        for source in ("startup", "clear", "resume", "fork"):
            self.assertEqual(self.event(source=source), b"")
        self.assertEqual(self.event(hook_event_name="PostCompact"), b"")
        out = self.event(transcript_path="never-open", prompt="SECRET")
        self.assertNotIn(b"SECRET", out)
        self.assertNotIn(self.sid.encode(), out)
        self.assertTrue(json.loads(out)["hookSpecificOutput"]["additionalContext"])
        self.invoke("off")
        self.assertEqual(self.event(), b"")

    def test_fail_closed(self):
        install(self.home, compact=True)
        self.assertNotEqual(self.invoke("on", sid="", check=False).returncode, 0)
        self.assertEqual(self.invoke(payload=b"broken").stdout, b"")
        for bad in (None, 5, "../CORE.md", "", "unknown"):
            self.assertEqual(self.event(session_id=bad), b"")
        self.invoke("on")
        flag = self.script.parent / ".compact-sessions" / self.sid
        self.assertEqual(flag.read_bytes(), b"")
        flag.write_bytes(b"unexpected content")
        self.assertEqual(self.event(), b"")


if __name__ == "__main__":
    unittest.main()
