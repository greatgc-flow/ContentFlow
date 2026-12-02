"""Offline receipts for the optional tool catalog and its CLI."""
from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
from io import BytesIO, StringIO
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import sleep
import unittest
from unittest.mock import patch
from urllib.request import Request
from urllib.parse import urlsplit
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from contentflow import tool_catalog, tools_cli
from contentflow.__main__ import main
from tools import refresh_tool_catalog


def entry(kind="zip", name="bin/fake.exe", **fields):
    return {
        "id": "fake",
        "title": "Fixture tool",
        "kind": kind,
        "version": "1.0",
        "homepage": "https://example.invalid/",
        "url": "https://example.invalid/tool/1.0",
        "sha256": "TBD",
        "max_bytes": 1024 * 1024,
        "bins": [name],
        "canary": {"argv": [name, "--version"], "expect_regex": r"^fixture 1\.0$", "timeout_sec": 5},
        "notes": "Use the fixture tool.",
    } | fields


class ToolCatalogTests(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(self.enterContext(TemporaryDirectory()))
        self.root = self.scratch / "tool storage"
        self.destination = self.root / "fake/1.0"

    def cli(self, tool, *argv):
        stdout, stderr = StringIO(), StringIO()
        with (patch.object(tool_catalog, "catalog", return_value={tool["id"]: tool}),
              redirect_stdout(stdout), redirect_stderr(stderr)):
            code = main(["tools", *map(str, argv), "--tools-dir", str(self.root)])
        return code, stdout.getvalue().strip(), stderr.getvalue().strip()

    def archive(self, *members):
        source = self.scratch / "fixture.zip"
        with ZipFile(source, "w") as archive:
            archive.writestr("bin/fake.exe", b"synthetic executable")
            for member in members:
                archive.writestr(member, b"synthetic payload")
        return source, entry(sha256=sha256(source.read_bytes()).hexdigest(), size=source.stat().st_size)

    def assert_clean(self):
        self.assertFalse(self.destination.exists())
        self.assertEqual(list(self.root.rglob("*.partial")), [])
        self.assertEqual(list(self.root.rglob("*.staging")), [])

    def test_link_download_host_matches_homepage_or_is_explained(self):
        for tool in tool_catalog.catalog().values():
            if tool["kind"] != "link":
                continue
            with self.subTest(tool=tool["id"]):
                host = urlsplit(tool["url"]).hostname
                if host != urlsplit(tool["homepage"]).hostname:
                    self.assertIn(host, tool["notes"])

    def test_bundled_windows_catalog_shape_and_ownership(self):
        entries = tool_catalog.catalog()
        self.assertEqual(set(entries), {
            "markitdown-gc", "poppler", "tesseract", "tessdata-eng", "tessdata-kor",
            "whisper-cpp", "whisper-model-base", "espeak-ng", "ffmpeg", "pandoc",
            "graphviz", "libreoffice", "faster-whisper", "mermaid-cli",
        })
        self.assertFalse(set(entries) & set(
            "ripgrep rg bat fd delta fzf jq gh sqlite sqlite3 oh-my-posh exiftool yq sd hyperfine "
            "dust ouch python node nodejs git vscode vs-code pwsh powershell".split()
        ))
        required = {"id", "title", "version", "homepage", "license", "kind", "url", "sha256",
                    "max_bytes", "bins", "canary", "used_by", "notes"}
        for tool in entries.values():
            with self.subTest(tool=tool["id"]):
                self.assertEqual(set(tool) - {"size"}, required)
                for key in ("title", "version", "license", "notes"):
                    self.assertTrue(isinstance(tool[key], str) and tool[key])
                for key in ("url", "homepage"):
                    tool_catalog.require_https(tool[key])
                self.assertNotIn("latest", tool["url"].lower())
                self.assertIn(tool["kind"], {"zip", "file", "pip", "link"})
                self.assertRegex(tool["sha256"], r"^(?:[a-f0-9]{64}|TBD)$")
                self.assertIs(type(tool["max_bytes"]), int)
                self.assertIsInstance(tool["used_by"], list)
                self.assertTrue(all(isinstance(use, str) for use in tool["used_by"]))
                self.assertIsInstance(tool["bins"], list)
                self.assertTrue(tool["bins"])
                self.assertEqual(len(set(tool["bins"])), len(tool["bins"]))
                for name in tool["bins"]:
                    tools_cli.safe_parts(name)
                canary = tool["canary"]
                self.assertEqual(set(canary), {"argv", "expect_regex", "timeout_sec"})
                self.assertIsInstance(canary["argv"], list)
                self.assertTrue(all(isinstance(arg, str) for arg in canary["argv"]))
                self.assertGreater(canary["timeout_sec"], 0)
                re.compile(canary["expect_regex"])
                if tool["kind"] in {"zip", "file"}:
                    self.assertIn(tool["version"], tool["url"])
                    self.assertGreater(tool["max_bytes"], 0)
                    if "size" in tool:
                        self.assertGreater(tool["size"], 0)
                        self.assertLessEqual(tool["size"], tool["max_bytes"])
                if tool["kind"] == "file":
                    self.assertEqual(len(tool["bins"]), 1)
                else:
                    self.assertTrue(canary["argv"])

    def test_zip_success_publishes_only_after_extraction_and_lists_paths(self):
        source, tool = self.archive("bin/support.dll")
        with patch.object(Path, "rename", autospec=True, side_effect=self._publish) as rename:
            self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 0)
        rename.assert_called_once()
        executable = self.destination / "bin/fake.exe"
        self.assertTrue(executable.is_file())
        self.assertTrue((self.destination / "bin/support.dll").is_file())
        self.assertEqual(set(self.root.iterdir()), {self.root / "fake", self.root / ".locks"})
        self.assertEqual(self.cli(tool, "path", "fake", "fake")[1],
                         f"{executable}\t{sha256(executable.read_bytes()).hexdigest()}")
        report = self.cli(tool, "list", "--json")
        self.assertEqual(json.loads(report[1]), [tool | {"installed": True}])
        source.write_bytes(b"bad ZIP")
        self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 2)
        self.assertTrue(executable.is_file())

    def _publish(self, staged, destination):
        self.assertFalse(destination.exists())
        self.assertEqual(destination, self.destination)
        self.assertTrue((staged / "bin/fake.exe").is_file())
        self.assertEqual(json.loads((staged / tools_cli.OWNER_MARKER).read_text(encoding="utf-8")), {
            "id": "fake", "version": "1.0", "sha256": sha256((self.scratch / "fixture.zip").read_bytes()).hexdigest(),
        })
        os.rename(staged, destination)

    def test_refuses_bad_hash_oversize_and_tbd_before_extraction(self):
        source, tool = self.archive()
        for fields, expected in [
            ({"sha256": "0" * 64}, "hash or size mismatch"),
            ({"max_bytes": source.stat().st_size - 1}, "exceeds max_bytes"),
            ({"sha256": "TBD"}, "requires a verified catalog SHA-256"),
        ]:
            with self.subTest(fields=fields), patch.object(tools_cli, "extract_zip") as extract:
                code, _, error = self.cli(tool | fields, "install", "fake", "--from", source)
                self.assertEqual(code, 2)
                self.assertIn(expected, error)
                extract.assert_not_called()
                self.assert_clean()

    def test_refuses_zip_slip_absolute_drive_symlink_and_collisions(self):
        link = ZipInfo("bin/link")
        link.create_system = 3
        link.external_attr = (stat.S_IFLNK | 0o777) << 16
        for member in ("../outside", "/absolute", "C:/absolute", r"..\escape", "bin/x:ads",
                       "bin/CON.exe", "bin/FAKE.EXE", link):
            with self.subTest(member=member):
                source, tool = self.archive(member)
                code, _, error = self.cli(tool, "install", "fake", "--from", source)
                self.assertEqual(code, 2)
                self.assertIn("unsafe", error)
                self.assert_clean()

    def test_refuses_excessive_zip_member_count_and_uncompressed_size(self):
        source = self.scratch / "fixture.zip"
        with ZipFile(source, "w", compression=ZIP_DEFLATED) as archive:
            archive.writestr("bin/fake.exe", b"a" * 8192)
            archive.writestr("bin/support.dll", b"fixture")
        size = source.stat().st_size
        tool = entry(sha256=sha256(source.read_bytes()).hexdigest(), size=size, max_bytes=size)
        for cap, expected in [(1, "member count limit"), (100_000, "uncompressed size limit")]:
            with self.subTest(cap=cap), patch.object(tools_cli, "MAX_ZIP_MEMBERS", cap):
                code, _, error = self.cli(tool, "install", "fake", "--from", source)
                self.assertEqual(code, 2)
                self.assertIn(expected, error)
                self.assert_clean()

    def test_file_install_path_and_integrity_canary(self):
        source = self.scratch / "source"
        source.write_bytes(b"fixture data")
        digest = sha256(source.read_bytes()).hexdigest()
        tool = entry("file", "model/data.bin", sha256=digest)
        expected = self.destination / "model/data.bin"
        self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 0)
        self.assertEqual(self.cli(tool, "path", "fake")[1], f"{expected}\t{digest}")
        self.assertEqual(self.cli(tool, "check", "fake"), (0, f"fake OK\t{expected}\t1.0", ""))
        expected.write_bytes(b"changed")
        code, output, _ = self.cli(tool, "check")
        self.assertEqual(code, 1)
        self.assertIn("file hash or size mismatch", output)

    def test_link_prints_instructions_and_use_path_for_real_canary(self):
        executable = Path(sys.executable).resolve()
        tool = entry("link", executable.name, canary={
            "argv": [executable.name, "-I", "-c", "print('fixture 1.0')"],
            "expect_regex": r"^fixture 1\.0$", "timeout_sec": 10,
        })
        with patch.dict(os.environ, {"PATH": str(executable.parent)}):
            self.assertEqual(self.cli(tool, "install", "fake"),
                             (0, "Fixture tool: https://example.invalid/\nUse the fixture tool.", ""))
            self.assertEqual(self.cli(tool, "check"), (0, f"fake OK\t{executable}\tfixture 1.0", ""))
        self.assertFalse(self.root.exists())

    def test_zip_canary_uses_absolute_path_and_redirects_to_file(self):
        source, tool = self.archive()
        self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 0)
        executable = self.destination / "bin/fake.exe"
        def start(argv, **options):
            self.assertEqual(argv, [executable, "--version"])
            self.assertFalse(options["shell"])
            self.assertEqual(options["stderr"], subprocess.STDOUT)
            options["stdout"].write(b"fixture 1.0\n")
            return popen.return_value

        with patch.object(subprocess, "Popen", side_effect=start) as popen:
            process = popen.return_value.__enter__.return_value
            process.returncode = 0
            self.assertEqual(self.cli(tool, "check", "fake"), (0, f"fake OK\t{executable}\tfixture 1.0", ""))
            process.wait.assert_called_once_with(timeout=5)

    def test_canary_timeout_kills_sleeping_child(self):
        executable = Path(sys.executable).resolve()
        ready, survived = self.scratch / "child-ready", self.scratch / "child-survived"
        child = (f"from pathlib import Path; import time; Path({str(ready)!r}).touch(); "
                 f"time.sleep(4); Path({str(survived)!r}).touch()")
        parent = (f"import subprocess, sys, time; subprocess.Popen([sys.executable, '-I', '-c', {child!r}]); "
                  "print('fixture 1.0', flush=True); time.sleep(30)")
        tool = entry("link", executable.name, canary={
            "argv": [executable.name, "-I", "-c", parent],
            "expect_regex": r"^fixture 1\.0$", "timeout_sec": 3,
        })
        with patch.dict(os.environ, {"PATH": str(executable.parent)}):
            code, output, _ = self.cli(tool, "check", "fake")
        self.assertEqual(code, 1)
        self.assertIn("fixture 1.0 (timed out after 3s", output)
        self.assertTrue(ready.is_file())
        sleep(4)
        self.assertFalse(survived.exists())

    def test_remove_limits_deletion_to_the_tool_tree(self):
        source, tool = self.archive()
        self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 0)
        neighbor = self.root / "neighbor"
        outside = self.scratch / "outside"
        neighbor.mkdir()
        outside.mkdir()
        self.assertEqual(self.cli(tool, "remove", "../outside")[0], 2)
        with self.assertRaisesRegex(ValueError, "outside tools-dir"):
            tools_cli.remove_tool(self.root, {"id": "../outside"})
        self.assertEqual(self.cli(tool, "remove", "fake")[0], 0)
        self.assertEqual(set(self.root.iterdir()), {neighbor, self.root / ".locks"})
        self.assertTrue(outside.is_dir())

    def test_remove_refuses_links_and_unowned_versions(self):
        self.destination.mkdir(parents=True)
        tool = entry("link")
        code, _, error = self.cli(tool, "remove", "fake")
        self.assertEqual(code, 2)
        self.assertIn("is a link entry", error)
        code, _, error = self.cli(entry(), "remove", "fake")
        self.assertEqual(code, 2)
        self.assertIn("no owned versions", error)
        source, tool = self.archive()
        old_tool = tool | {"version": "0.9"}
        self.assertEqual(self.cli(old_tool, "install", "fake", "--from", source)[0], 0)
        self.assertEqual(self.cli(tool, "remove", "fake")[0], 0)
        self.assertFalse((self.destination.parent / "0.9").exists())
        self.assertTrue(self.destination.is_dir())

    def test_busy_tool_rejects_install_and_remove_then_cleans_stale_staging(self):
        source, tool = self.archive()
        stale = self.root / ".locks/fake.staging"
        with tools_cli.tool_lock(self.root, "fake"):
            (stale / "staged").mkdir(parents=True)
            (stale / "artifact.partial").touch()
            for args in [("install", "fake", "--from", source), ("remove", "fake")]:
                code, _, error = self.cli(tool, *args)
                self.assertEqual(code, 2)
                self.assertIn("another tools command is using fake", error)
                self.assertTrue((stale / "artifact.partial").is_file())
        self.assertEqual(self.cli(tool, "install", "fake", "--from", source)[0], 0)
        self.assertFalse(stale.exists())

    def test_tools_directory_precedence_uses_engram_shim_layout(self):
        pack_sys = self.scratch / "renamed-system"
        slot = pack_sys / "ContentFlow"
        prefix = slot / "app/venvs" / ("gen-" + "a" * 64)
        with patch.dict(os.environ, {"PACK_SYS": str(pack_sys), "LOCALAPPDATA": str(self.scratch)}, clear=True):
            self.assertEqual(tools_cli.tools_directory(None), self.scratch / "ContentFlow/tools")
            with patch.object(sys, "prefix", str(prefix)):
                self.assertEqual(tools_cli.tools_directory(None), slot / "tools")
                with patch.dict(os.environ, {"CONTENTFLOW_TOOLS_DIR": str(self.root)}):
                    self.assertEqual(tools_cli.tools_directory(None), self.root)
                    self.assertEqual(tools_cli.tools_directory(self.scratch), self.scratch)

    def test_pip_runs_only_in_a_tool_venv_and_cleans_up_after_failure(self):
        relative = "venv/Scripts/python.exe" if os.name == "nt" else "venv/bin/python"
        tool = entry("pip", relative)
        python = self.destination / relative
        fail_install = True

        def create_venv(argv, **options):
            if argv[0] == sys.executable:
                python.parent.mkdir(parents=True)
                python.touch()
                return
            self.assertEqual(argv, [python, "-I", "-m", "pip", "--isolated", "install", "--index-url",
                                    "https://pypi.org/simple", "--only-binary=:all:", "fake==1.0"])
            self.assertEqual(options["env"]["PIP_CONFIG_FILE"], os.devnull)
            self.assertTrue((self.destination / tools_cli.PIP_PENDING).is_file())
            if fail_install:
                raise subprocess.CalledProcessError(1, argv)

        with patch.object(subprocess, "run", side_effect=create_venv) as run:
            self.assertEqual(self.cli(tool, "install", "fake")[0], 2)
        self.assertEqual(run.call_args_list[0].args[0],
                         [sys.executable, "-I", "-m", "venv", self.destination / "venv"])
        self.assertFalse(self.destination.exists())
        self.destination.mkdir()
        tools_cli.write_marker(self.destination, tool)
        (self.destination / tools_cli.PIP_PENDING).touch()
        fail_install = False
        with patch.object(subprocess, "run", side_effect=create_venv):
            self.assertEqual(self.cli(tool, "install", "fake")[0], 0)
        self.assertTrue(tools_cli.owns_version(self.destination, "fake"))
        self.assertFalse((self.destination / tools_cli.PIP_PENDING).exists())

    def test_download_and_redirects_offline(self):
        source, tool = self.archive()
        response = BytesIO(source.read_bytes())
        response.geturl = lambda: "https://cdn.example.invalid/tool"
        with patch.object(tool_catalog, "build_opener") as opener:
            opener.return_value.open.return_value = response
            self.assertEqual(self.cli(tool, "install", "fake")[0], 0)
            opener.return_value.open.assert_called_once_with(tool["url"], timeout=30)
        with patch.object(tool_catalog, "build_opener") as opener:
            opener.return_value.open.return_value = BytesIO(b"oversize")
            opener.return_value.open.return_value.geturl = response.geturl
            with self.assertRaisesRegex(ValueError, "exceeds max_bytes"):
                tool_catalog.download(tool["url"], 1)
            with self.assertRaisesRegex(ValueError, "require HTTPS"):
                tool_catalog.download("http://example.invalid/tool", 100)
        redirect = tool_catalog.HTTPSRedirects()
        request = Request(tool["url"])
        self.assertEqual(redirect.redirect_request(request, None, 302, "", {}, response.geturl()).full_url,
                         response.geturl())
        with self.assertRaisesRegex(ValueError, "require HTTPS"):
            redirect.redirect_request(request, None, 302, "", {}, "http://example.invalid/tool")

    def test_refresh_writes_stable_hashes_and_size_and_check_is_read_only(self):
        path = self.scratch / "tools.json"
        tool = entry("file")
        manual = entry("link", id="manual")
        original = json.dumps([tool, manual]).encode()
        path.write_bytes(original)
        digest = sha256(b"fixture").hexdigest()
        with (patch.object(refresh_tool_catalog, "CATALOG", path),
              patch.object(tool_catalog, "download", return_value=(digest, 7)) as download,
              redirect_stdout(StringIO()), redirect_stderr(StringIO())):
            self.assertEqual(refresh_tool_catalog.main(["--check"]), 1)
            self.assertEqual(path.read_bytes(), original)
            self.assertEqual(refresh_tool_catalog.main([]), 0)
            updated = path.read_bytes()
            self.assertEqual(json.loads(updated), [tool | {"sha256": digest, "size": 7}, manual])
            self.assertEqual(refresh_tool_catalog.main(["--check"]), 0)
            self.assertEqual(refresh_tool_catalog.main([]), 0)
            self.assertEqual(path.read_bytes(), updated)
            self.assertEqual(download.call_count, 4)
