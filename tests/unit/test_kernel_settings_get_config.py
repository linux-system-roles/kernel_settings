# -*- coding: utf-8 -*-

# SPDX-License-Identifier: MIT
# Assisted by Claude Code using model Claude Opus 5.6
"""Unit tests for the kernel_settings_get_config module."""

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import os
import tempfile
import unittest

import kernel_settings_get_config

CONFIG = """# system_role:kernel_settings

[main]
summary = kernel settings
[sysctl]
fs.file-max = 400000
net.ipv4.ip_local_reserved_ports = 8080,9148
[systemd]
cpu_affinity = 0,2
"""


class _FakeModule(object):
    def __init__(self, path):
        self.params = {"path": path}
        self.result = None

    def exit_json(self, **kwargs):
        self.result = kwargs


class GetConfigTest(unittest.TestCase):
    def setUp(self):
        file_desc, self.path = tempfile.mkstemp()
        with os.fdopen(file_desc, "w") as config_file:
            config_file.write(CONFIG)
        self.addCleanup(os.unlink, self.path)
        self.addCleanup(
            setattr,
            kernel_settings_get_config,
            "AnsibleModule",
            kernel_settings_get_config.AnsibleModule,
        )

    def _get_config(self, path):
        module = _FakeModule(path)
        kernel_settings_get_config.AnsibleModule = lambda **kwargs: module
        kernel_settings_get_config.run_module()
        return module.result["data"]

    def test_values_with_commas_are_not_split(self):
        data = self._get_config(self.path)
        self.assertEqual(
            data["sysctl"],
            {
                "fs.file-max": "400000",
                "net.ipv4.ip_local_reserved_ports": "8080,9148",
            },
        )
        self.assertEqual(data["systemd"], {"cpu_affinity": "0,2"})


if __name__ == "__main__":
    unittest.main()
