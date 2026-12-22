"""Offline regression tests. No actual agy requests."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).with_name("agy01.py").resolve()


class Handoff(unittest.TestCase):
    def test_resume(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            def call(*cmd):
                return subprocess.run(cmd, cwd=root, capture_output=True, text=True)
            def git(*cmd):
                x = call("git", *cmd)
                self.assertEqual(x.returncode, 0)
                return x.stdout
            git("init", "-q", "-b", "test")
            for path in ("AGENTS.md", "MASTER_PROTOCOL.md"):
                (root/path).write_text(path)
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                "commit", "-qm", "test")
            (root/"tools").mkdir()
            (root/"tools/agy01.py").write_bytes(SCRIPT.read_bytes())
            fake = root/"agy"
            fake.write_text("""#!/bin/sh
case "$*" in
  *neon*) case "$FAULT" in
    timeout) echo "print timeout"; exit 1;;
    permission) echo "auto-denied"; exit 1;;
    partial) echo "BEGIN_RESULT"; exit 0;;
  esac;;
esac
printf 'BEGIN_RESULT\\nok\\nEND_RESULT\\n'
""")
            fake.chmod(0o700)
            plan = {"id":"demo", "tasks":[{"id":"a","prompt":"sample"},
                                         {"id":"b","role":"audit","prompt":"audit"}]}
            (root/"job.json").write_text(json.dumps(plan))
            folder = root/".git/agy01/demo"
            def run(fault="", *args):
                with patch.dict(os.environ, PATH=name+":"+os.environ["PATH"], FAULT=fault):
                    return call("python3","tools/agy01.py","job.json",*args)
            for i, fault in enumerate(("permission","timeout","partial"),1):
                self.assertEqual(run(fault).returncode,1)
                self.assertFalse((folder/"b.md").exists())
                self.assertIn("incomplete" if i==3 else fault,run("","--status").stdout)
            self.assertEqual(run().returncode,0)
            self.assertEqual(run().stdout.count("cached"),2)
            for key,n in (("a",1),("b",4)):
                self.assertEqual(json.loads((folder/(key+".json")).read_text())["attempt"],n)
            self.assertEqual(git("worktree","list").count("[test]"),1)
            self.assertEqual(git("branch","--list","agy/*"),"")
            (folder/"a.md").write_text("modified")
            self.assertIn("artifact changed", run().stderr)


if __name__=="__main__":
    unittest.main()
