import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from zipfile import ZipFile

from minotaurus import _export_datapack_zip


class DatapackExportTests(unittest.TestCase):
    def test_zip_contains_only_preview_files_at_root(self):
        files = {
            "pack.mcmeta": b"{}",
            str(Path("data/minotaurus/function/maze.mcfunction")): "say Привет".encode(),
        }
        with TemporaryDirectory() as folder:
            target = Path(folder) / "лабиринт.zip"
            with ZipFile(target, "w") as archive:
                archive.writestr("old", b"")
            _export_datapack_zip(target, files)
            with ZipFile(target) as archive:
                self.assertEqual(
                    {name: archive.read(name) for name in archive.namelist()},
                    {Path(name).as_posix(): data for name, data in files.items()},
                )

    def test_write_failure_preserves_existing_file(self):
        with TemporaryDirectory() as folder:
            target = Path(folder) / "maze.zip"
            target.write_bytes(b"previous")
            with patch.object(ZipFile, "writestr", side_effect=OSError("disk full")):
                with self.assertRaises(OSError):
                    _export_datapack_zip(target, {"pack.mcmeta": b"{}"})
            self.assertEqual(target.read_bytes(), b"previous")
            self.assertEqual(list(target.parent.iterdir()), [target])
