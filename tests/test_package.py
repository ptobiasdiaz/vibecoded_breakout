import subprocess
import sys
import unittest
from importlib.metadata import distribution
from tempfile import TemporaryDirectory


class PackageTests(unittest.TestCase):
    def test_installed_entry_points(self):
        package = distribution("vibecoded-breakout")
        script = package.entry_points["vibecoded-breakout"]
        self.assertEqual(script.group, "console_scripts")
        import vibecoded_breakout

        self.assertIs(script.load(), vibecoded_breakout.main)
        with TemporaryDirectory() as directory:
            output = subprocess.check_output(
                [sys.executable, "-I", "-m", "vibecoded_breakout"],
                cwd=directory,
                text=True,
            )
        self.assertEqual(output.strip(), "Vibecoded Breakout")
