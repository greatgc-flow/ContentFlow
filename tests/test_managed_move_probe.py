"""Portable evidence used by the native managed move probe."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.probe_managed_move import fingerprint, require_standard_user, runtime_lock


class ManagedMoveProbeTests(unittest.TestCase):
    def test_standard_user_proof_requires_explicit_non_admin_result(self):
        self.assertIs(require_standard_user(False), False)
        for result in (True, None, 0):
            with self.subTest(result=result), self.assertRaisesRegex(ValueError, "standard-user"):
                require_standard_user(result)

    def test_runtime_lock_pins_exact_wheel_bytes_and_base(self):
        wheel = Path("contentflow-0.1.0.dev0-py3-none-any.whl")
        raw = runtime_lock("a" * 64, wheel, b"exact wheel bytes")
        self.assertEqual(json.loads(raw), {"schema": 1, "build_sha256": "a" * 64, "wheels": [
            {"filename": wheel.name, "sha256": sha256(b"exact wheel bytes").hexdigest()}]})
        self.assertNotEqual(raw, runtime_lock("a" * 64, wheel, b"different wheel bytes"))
        self.assertNotEqual(raw, runtime_lock("b" * 64, wheel, b"exact wheel bytes"))

    def test_fingerprint_uses_relative_names_and_detects_byte_changes(self):
        with TemporaryDirectory() as scratch:
            root = Path(scratch)
            first = root / "source"
            (first / "작업공간").mkdir(parents=True)
            local = first / "작업공간/data.sqlite3"
            local.write_bytes(b"exact local bytes")
            evidence = fingerprint(first)
            self.assertEqual(set(evidence), {"작업공간/data.sqlite3"})
            moved = first.rename(root / "destination")
            self.assertEqual(fingerprint(moved), evidence)
            (moved / "작업공간/data.sqlite3").write_bytes(b"changed")
            self.assertNotEqual(fingerprint(moved), evidence)
