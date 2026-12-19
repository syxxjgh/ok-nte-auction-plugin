"""End-to-end packaging and ok-script isolated loading tests for the plugin."""

import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

from ok.core.plugins import forget_plugin_modules, import_plugin_class
from ok.core.script_packager import import_script, inspect_script_archive
from ok.util.version import compare_versions

from src.tasks.BaseNTETask import BaseNTETask
from src.tasks.NTEOneTimeTask import NTEOneTimeTask

_ROOT = Path(__file__).resolve().parent.parent
_BUILD_SCRIPT = _ROOT / "scripts" / "build_plugin.py"
_SPEC = importlib.util.spec_from_file_location("build_plugin", _BUILD_SCRIPT)
assert _SPEC is not None and _SPEC.loader is not None
_BUILD_MOD = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_BUILD_MOD)


class TestPluginPackage(unittest.TestCase):
    def test_build_import_and_load_via_ok_plugin_loader(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            archive = tmp / "auto_bid_auction.okscript"
            import_base = tmp / "ok_import"

            built = _BUILD_MOD.build_plugin(_ROOT / "plugin", archive, version="v1.0.0")
            self.assertEqual(built, archive)
            self.assertTrue(archive.is_file())

            manifest = inspect_script_archive(str(archive))
            self.assertEqual(manifest["file_name"], "auto_bid_auction")
            self.assertEqual(manifest["script_name"], "自动拍卖")
            self.assertEqual(manifest["version"], "1.0.0")
            self.assertEqual(manifest["tasks"], [["AutoBidAuctionTask", "AutoBidAuctionTask"]])

            ok, message, import_folder = import_script(str(archive), import_base=str(import_base))
            self.assertTrue(ok, message)
            self.assertTrue((Path(import_folder) / "manifest.json").is_file())
            self.assertTrue((Path(import_folder) / "AutoBidAuctionTask.py").is_file())
            self.assertTrue((Path(import_folder) / "auction" / "__init__.py").is_file())

            try:
                cls = import_plugin_class(import_folder, ["AutoBidAuctionTask", "AutoBidAuctionTask"])
                self.assertTrue(issubclass(cls, BaseNTETask))
                self.assertTrue(issubclass(cls, NTEOneTimeTask))
                self.assertNotIn("src.tasks.auction", sys.modules)
            finally:
                forget_plugin_modules(import_folder)

    def test_release_version_comparison_compatible(self):
        self.assertEqual(compare_versions("v1.0.0", "1.0.0"), 0)
        self.assertGreater(compare_versions("v1.0.1", "1.0.0"), 0)


if __name__ == "__main__":
    unittest.main()
