from contextlib import redirect_stdout
from importlib import import_module
from io import StringIO
from pathlib import Path
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[1]


class InstallDocsTests(unittest.TestCase):
    def test_check_readme_lite_install_commands(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        guide = (ROOT / "docs/INSTALL.md").read_text(encoding="utf-8")
        install = "engram pack install contentflow"
        preview = r".\contentflow-venv\Scripts\contentflow.exe brief preview"

        for document in (readme, guide):
            self.assertIn(install, document.splitlines())
            self.assertIn(preview, document.splitlines())
        for obsolete in ("pre-tdd", "design only", "future command", "--profile lite"):
            self.assertNotIn(obsolete, readme.lower())

        manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        module, entry_point = manifest["project"]["scripts"]["contentflow"].split(":")
        cli = getattr(import_module(module), entry_point)
        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(cli(preview.split()[1:]), 0)
        self.assertIn("Relative decrease: 25%", output.getvalue())
