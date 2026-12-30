import json
import unittest

from toolchain_pin import PIN, check_commands


HELP = """positional arguments:
  <command>
    synthesize          synthesize RTL
    place-and-route     prepare for sta
    sta
    functional-verification
                        sta appears in this wrapped description too
    extract
    lvs
    erc
    drc
    version
"""


class CapabilityCheck(unittest.TestCase):
    def setUp(self):
        self.pin = json.loads(PIN.read_text())

    def test_sta_in_prose(self):
        help_text = HELP.replace("    sta\n", "")
        for layout in (False, True):
            with self.subTest(layout=layout), self.assertRaisesRegex(SystemExit, "'sta'"):
                check_commands(help_text, self.pin, layout=layout)

    def test_layout_only_commands(self):
        for command in ("drc", "version"):
            help_text = HELP.replace(f"    {command}\n", "")
            with self.subTest(command=command):
                check_commands(help_text, self.pin)
                with self.assertRaisesRegex(SystemExit, f"'{command}'"):
                    check_commands(help_text, self.pin, layout=True)
