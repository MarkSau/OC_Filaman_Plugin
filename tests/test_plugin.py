import asyncio
import configparser
import importlib.util
import json
import sys
import types
import unittest
from enum import IntFlag
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock


ROOT = Path(__file__).resolve().parents[1]


def load_plugin():
    """Load the component with the Moonraker interfaces it imports."""
    for name in ("moonraker", "moonraker.components"):
        package = types.ModuleType(name)
        package.__path__ = []
        sys.modules[name] = package
    common = types.ModuleType("moonraker.common")

    class RequestType(IntFlag):
        GET = 1
        POST = 2

    common.RequestType = RequestType
    common.HistoryFieldData = MagicMock
    sys.modules[common.__name__] = common
    spec = importlib.util.spec_from_file_location(
        "moonraker.components.oc_filaman", ROOT / "moonraker" / "oc_filaman.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def make_manager(module):
    server = MagicMock()
    server.error.side_effect = lambda message, *args: ValueError(message)
    components = {
        name: MagicMock()
        for name in ("history", "klippy_apis", "http_client", "database", "announcements")
    }
    server.lookup_component.side_effect = lambda name: components[name]
    eventloop = server.get_event_loop.return_value
    eventloop.create_task.side_effect = lambda coroutine: coroutine.close()
    config = MagicMock()
    config.get_server.return_value = server
    config.get.side_effect = lambda key, default=None: {
        "server": "http://filaman:8000",
    }.get(key, default)
    config.getint.side_effect = lambda key, default=None, **kwargs: default
    config.getfloat.side_effect = lambda key, default=None, **kwargs: default
    config.getboolean.side_effect = lambda key, default=None, **kwargs: default
    config.getdict.side_effect = lambda key, default=None, **kwargs: default
    config.error.side_effect = lambda message, *args: ValueError(message)
    return module.load_component(config), server, components


class PluginTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.module = load_plugin()

    def test_manifest_and_config(self):
        manifest = json.loads((ROOT / "opencreator-plugin.json").read_text())
        self.assertEqual(manifest["id"], "oc_filaman")
        for path in manifest["moonraker_components"]:
            self.assertTrue((ROOT / path).is_file())
        self.assertTrue((ROOT / manifest["moonraker_config"]).is_file())
        parser = configparser.ConfigParser(interpolation=None)
        parser.read(ROOT / manifest["moonraker_config"])
        self.assertEqual(parser.sections(), [])

    def test_registers_primary_and_compatibility_endpoints(self):
        _, server, _ = make_manager(self.module)
        paths = {call.args[0] for call in server.register_endpoint.call_args_list}
        for prefix in ("/server/filaman", "/server/spoolman"):
            for suffix in ("spool_id", "spool_ids", "status", "proxy", "repush"):
                self.assertIn(f"{prefix}/{suffix}", paths)

    def test_discovery_and_per_extruder_assignment(self):
        manager, _, components = make_manager(self.module)
        manager._known_extruders = {"extruder", "extruder12"}
        self.assertEqual(
            manager._sensor_to_extruder("extruder12_runout", manager._known_extruders),
            "extruder12",
        )
        self.assertIsNone(
            manager._sensor_to_extruder("unknown", manager._known_extruders)
        )
        manager.set_extruder_spool("extruder12", 42)
        self.assertEqual(manager.extruder_spools["extruder12"], 42)
        self.assertIsNone(manager.spool_id)
        self.assertTrue(components["database"].insert_item.called)
        with self.assertRaises(ValueError):
            manager.set_extruder_spool("extruder99", 42)

    def test_no_printer_specific_request_without_object(self):
        manager, _, components = make_manager(self.module)
        asyncio.run(manager._push_spool_to_printer("extruder", 42))
        components["http_client"].request.assert_not_called()

    def test_printer_specific_request_when_object_exists(self):
        manager, server, components = make_manager(self.module)
        manager._has_filament_detect = True
        server.get_host_info.return_value = {"port": 7125}
        response = MagicMock()
        response.has_error.return_value = False
        components["http_client"].request = AsyncMock(return_value=response)
        asyncio.run(manager._push_spool_to_printer("extruder", None))
        components["http_client"].request.assert_awaited_once()


if __name__ == "__main__":
    unittest.main()
