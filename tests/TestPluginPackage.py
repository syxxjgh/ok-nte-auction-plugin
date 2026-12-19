"""End-to-end packaging and ok-script isolated loading tests for the plugin."""

import importlib
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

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

            built = _BUILD_MOD.build_plugin(_ROOT / "plugin", archive, version="v1.0.1")
            self.assertEqual(built, archive)
            self.assertTrue(archive.is_file())

            manifest = inspect_script_archive(str(archive))
            self.assertEqual(manifest["file_name"], "auto_bid_auction")
            self.assertEqual(manifest["script_name"], "自动拍卖")
            self.assertEqual(manifest["version"], "1.0.1")
            self.assertEqual(manifest["tasks"], [["AutoBidAuctionTask", "AutoBidAuctionTask"]])

            ok, message, import_folder = import_script(str(archive), import_base=str(import_base))
            self.assertTrue(ok, message)
            self.assertTrue((Path(import_folder) / "manifest.json").is_file())
            self.assertTrue((Path(import_folder) / "AutoBidAuctionTask.py").is_file())
            self.assertTrue((Path(import_folder) / "auction" / "__init__.py").is_file())
            self.assertTrue((Path(import_folder) / "auction" / "group_lock.py").is_file())

            try:
                cls = import_plugin_class(import_folder, ["AutoBidAuctionTask", "AutoBidAuctionTask"])
                self.assertTrue(issubclass(cls, BaseNTETask))
                self.assertTrue(issubclass(cls, NTEOneTimeTask))
                self.assertNotIn("src.tasks.auction", sys.modules)
                self.assertEqual(cls.group_name, "都市闲趣")

                inst = object.__new__(cls)
                inst.group_name = "自动拍卖"
                self.assertEqual(inst.group_name, "都市闲趣")
            finally:
                forget_plugin_modules(import_folder)

    def test_inline_task_tab_skips_own_sidebar_and_shares_registry(self):
        from ok.ui.qt.plugins import imported_tabs as module

        plugin_dir = _ROOT / "plugin"
        cls = import_plugin_class(plugin_dir, ["AutoBidAuctionTask", "AutoBidAuctionTask"])
        ns = cls.__module__.rpartition(".")[0]
        group_lock = importlib.import_module(f"{ns}.auction.group_lock")

        tab_cls = module.ImportedTabs
        had_namespaces = hasattr(tab_cls, "_inline_task_namespaces")
        saved_namespaces = getattr(tab_cls, "_inline_task_namespaces", None)
        saved_create = tab_cls._create

        calls = []

        def fake_create(self, namespace, entry):
            calls.append((namespace, entry))
            return "created"

        try:
            if had_namespaces:
                delattr(tab_cls, "_inline_task_namespaces")
            tab_cls._create = fake_create

            with patch("ok.core.plugin_staging.finish_plugin_update") as mock_finish:
                self.assertTrue(group_lock.inline_task_tab("auto_bid_auction"))
                wrapped = tab_cls._create
                shared = tab_cls._inline_task_namespaces

                own_entry = {"tab_errors": {}}
                other_entry = {"tab_errors": {}}
                self.assertIsNone(wrapped(object(), "auto_bid_auction", own_entry))
                mock_finish.assert_called_once_with("auto_bid_auction", error=None)
                self.assertEqual(calls, [])

                self.assertEqual(wrapped(object(), "other_plugin", other_entry), "created")
                self.assertEqual(calls, [("other_plugin", other_entry)])

                self.assertTrue(group_lock.inline_task_tab("city_delivery"))
                self.assertIs(tab_cls._inline_task_namespaces, shared)
                self.assertIs(tab_cls._create, wrapped)
                self.assertIn("auto_bid_auction", shared)
                self.assertIn("city_delivery", shared)
        finally:
            tab_cls._create = saved_create
            if had_namespaces:
                tab_cls._inline_task_namespaces = saved_namespaces
            elif hasattr(tab_cls, "_inline_task_namespaces"):
                delattr(tab_cls, "_inline_task_namespaces")

    def test_release_version_comparison_compatible(self):
        self.assertEqual(compare_versions("v1.0.0", "1.0.0"), 0)
        self.assertGreater(compare_versions("v1.0.1", "1.0.0"), 0)


if __name__ == "__main__":
    unittest.main()
