"""Regression checks use temporary projects, real Bubblewrap and no network."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import linuxbox as box


class RunnerTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "project with spaces"
        self.project.mkdir()
        self.results = Path(tmp.name) / "reports"
        override = patch.object(box, "RESULTS", self.results)
        override.start()
        self.addCleanup(override.stop)

    def configure(self, **options):
        (self.project / "linuxbox.json").write_text(json.dumps(options))

    def outcome(self):
        folder, = self.results.iterdir()
        data = json.loads((folder / "test-results.json").read_text())
        self.assertTrue((folder / "execution.log").is_file())
        return folder, data

    def test_health(self):
        self.assertEqual(box.run(self.project, "check"), 0)

    def test_filtered_source_and_disposable_work(self):
        for name in (".git", "node_modules", "scratch", ".env.local", "build"):
            (self.project / name).touch()
        (self.project / "link").symlink_to("/etc/os-release")
        self.configure(exclude=["scratch"], run=["bash", "-ec",
            "test -f /source/linuxbox.json; test ! -w /source; "
            "for i in .git node_modules scratch .env.local build link; do "
            "test ! -e /source/$i; test ! -e /work/$i; done; echo done > saved.txt"])
        self.assertEqual(box.run(self.project, "run", "saved.txt"), 0)
        folder, data = self.outcome()
        self.assertEqual((folder / data["artifact"]).read_text(), "done\n")
        self.assertFalse((self.project / "saved.txt").exists())

    def test_bad_export_paths(self):
        (self.project / "link").symlink_to("/tmp")
        for name in ("../file", "/etc/passwd", "link/file", "CON.txt", "a:b", "a\\b"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                box.export_file(self.project, name, self.results)

    def test_failed_build_and_html(self):
        self.configure(build=["bash", "-c", "echo '<script>bad</script>'; exit 7"])
        self.assertEqual(box.run(self.project, "build", "ignored"), 7)
        folder, data = self.outcome()
        self.assertEqual(data["status"], "failed")
        self.assertEqual(data["steps"][0]["exit_code"], 7)
        self.assertNotIn("artifact", data)
        self.assertIn("&lt;script&gt;", (folder / "test-report.html").read_text())

    def test_timeout(self):
        self.configure(run=["sleep", "10"], timeout_seconds=1)
        self.assertEqual(box.run(self.project, "run"), 124)
        self.assertEqual(self.outcome()[1]["status"], "timeout")

    def test_limits(self):
        self.configure(memory_mb=256, cpu_seconds=5, run=["bash", "-ec",
            'test "$(ulimit -v)" = 262144; test "$(ulimit -t)" = 5'])
        self.assertEqual(box.run(self.project, "run"), 0)

    def test_invalid_config(self):
        for options in ({"run": "echo"}, {"timeout_seconds": 0}, {"mode": "new"},
                        {"build": []}, {"memory_mb": True}):
            self.configure(**options)
            with self.subTest(options=options), self.assertRaises(ValueError):
                box.settings(self.project)

    def test_python_missing_tests(self):
        (self.project / "main.py").touch()
        self.assertNotEqual(box.run(self.project, "test"), 0)

    def test_examples(self):
        for name, tool in (("python", "python3"), ("cpp", "cmake"), ("rust", "rustc")):
            with self.subTest(name=name):
                if not shutil.which(tool):
                    self.skipTest(f"Optional tool missing: {tool}")
                self.assertEqual(box.run(ROOT / "examples" / name, "test"), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
