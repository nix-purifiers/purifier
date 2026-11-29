# SPDX-License-Identifier: MIT
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from conda_native import ownership


class CondaNativeOwnership(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.prefix = self.root / "prefix"
        self.metadata = self.prefix / "conda-meta"
        self.metadata.mkdir(parents=True)
        (self.prefix / "lib").mkdir()
        (self.prefix / "include").mkdir()
        (self.prefix / "lib/libsample.so.1").write_bytes(b"library")
        (self.prefix / "lib/libsample.so").symlink_to("libsample.so.1")
        (self.prefix / "include/sample.h").write_bytes(b"header")
        self.record = {
            "name": "sample",
            "version": "1",
            "build": "test",
            "subdir": "linux-64",
            "fn": "sample-1-test.conda",
            "sha256": "1" * 64,
            "files": ["lib/libsample.so", "lib/libsample.so.1", "include/sample.h"],
        }
        self.write_record("sample", self.record)
        self.spec = {
            "producer": str(self.prefix),
            "packages": {"sample": {"filename": self.record["fn"], "sha256": self.record["sha256"]}},
            "targets": {
                "library": {
                    "owner": "sample",
                    "library": "lib/libsample.so",
                    "headers": {"include/sample.h": "sample"},
                }
            },
        }

    def write_record(self, key, record):
        (self.metadata / (key + ".json")).write_text(json.dumps(record))

    def test_resolves_owned_symlink_and_hashes_original_files(self):
        files = ownership(self.spec)["targets"]["library"]
        self.assertEqual(
            files["lib/libsample.so"],
            {"owner": "sample", "resolved": "lib/libsample.so.1", "sha256": hashlib.sha256(b"library").hexdigest()},
        )
        self.assertEqual(files["include/sample.h"]["sha256"], hashlib.sha256(b"header").hexdigest())

    def test_locked_archive_mismatch(self):
        self.write_record("sample", dict(self.record, sha256="2" * 64))
        with self.assertRaisesRegex(ValueError, "does not match the locked archive"):
            ownership(self.spec)

    def test_header_can_belong_to_a_separate_locked_package(self):
        header = "include/sample.h"
        dev = dict(
            self.record, name="sample-devel", fn="sample-devel-1-test.conda",
            sha256="2" * 64, files=[header],
        )
        self.write_record("sample", dict(self.record, files=self.record["files"][:-1]))
        self.write_record("sample-devel", dev)
        self.spec["packages"]["sample-devel"] = {"filename": dev["fn"], "sha256": dev["sha256"]}
        self.spec["targets"]["library"]["headers"][header] = "sample-devel"
        receipt = ownership(self.spec)
        self.assertEqual(receipt["targets"]["library"][header]["owner"], "sample-devel")

    def test_physical_file_has_competing_owner(self):
        self.write_record("foreign", dict(self.record, name="foreign", files=["lib/libsample.so.1"]))
        with self.assertRaisesRegex(ValueError, "not exclusively owned"):
            ownership(self.spec)

    def test_link_to_unowned_file_within_prefix(self):
        self.write_record("sample", dict(self.record, files=["lib/libsample.so", "include/sample.h"]))
        with self.assertRaisesRegex(ValueError, "not exclusively owned"):
            ownership(self.spec)

    def test_link_escapes_prefix(self):
        foreign = self.root / "outside.so"
        foreign.write_bytes(b"outside")
        alias = self.prefix / "lib/libsample.so"
        alias.unlink()
        alias.symlink_to(foreign)
        with self.assertRaisesRegex(ValueError, "escapes the installed prefix"):
            ownership(self.spec)


if __name__ == "__main__":
    unittest.main()
