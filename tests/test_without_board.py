"""Checks that need no hardware. A stand-in Pico answers instead of a real one.

Run from the main folder:   python -m unittest discover tests -v
"""

import contextlib
import io
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from sdl_usb import laptop  # noqa: E402

PROMPT = b"raw REPL; CTRL-B to exit\r\n>"


class FakeSerial:
    """Answers like MicroPython's raw REPL."""

    name = "micropython"
    sensor = 1
    silent = False
    commands = []

    def __init__(self, *args, **kwargs):
        self.is_open, self.reply, self.code = True, b"", b""

    def reset_input_buffer(self):
        self.reply = b""

    def flush(self):
        pass

    def close(self):
        self.is_open = False

    def read(self, n):
        data, self.reply = self.reply[:n], self.reply[n:]
        return data

    def write(self, data):
        if self.silent or data[:2] in (b"\r\x03", b"\r\x02"):
            return
        if data == b"\r\x01":
            self.reply, self.code = self.reply + PROMPT, b""
            return
        self.code += data
        if not self.code.endswith(b"\x04"):
            return
        code, self.code = self.code[:-1].decode(), b""
        if not code:
            self.reply += b"OK\r\nMPY: soft reboot\r\n" + PROMPT
            return
        compile(code, "sent to the Pico", "exec")  # must be valid Python
        FakeSerial.commands.append(code)
        out = error = ""
        if "sys.implementation.name" in code:
            out = json.dumps([self.name, "1.29.0", "Pico W", []])
        elif code == "print(json.dumps(grove))":
            out = str(self.sensor)
        elif code.startswith("print(json.dumps(measure("):
            out = json.dumps({"readings": [1, 2, 3, 4, 5, 6, 7, 8], "room": [0] * 8, "gain": 8})
        elif code == "1/0":
            error = "ZeroDivisionError: divide by zero"
        self.reply += b"OK" + out.encode() + b"\x04" + error.encode() + b"\x04>"


class WithFakePico(unittest.TestCase):
    def setUp(self):
        FakeSerial.name, FakeSerial.sensor, FakeSerial.silent, FakeSerial.commands = "micropython", 1, False, []
        for target, value in (("serial.Serial", FakeSerial), ("_ports", lambda: ["fake"])):
            patch = mock.patch.object(laptop.serial if "." in target else laptop, target.split(".")[-1], value)
            patch.start()
            self.addCleanup(patch.stop)
        self.addCleanup(lambda: laptop._open_lab and laptop._open_lab.close())
        self.printed = io.StringIO()
        redirect = contextlib.redirect_stdout(self.printed)
        redirect.__enter__()
        self.addCleanup(redirect.__exit__, None, None, None)

    def test_connect_measure_close(self):
        lab = laptop.PicoLab()
        self.assertEqual(lab.grove, 1)
        self.assertEqual(lab.measure(255, 0, 0), [1, 2, 3, 4, 5, 6, 7, 8])
        self.assertIn("print(json.dumps(measure(255, 0, 0, False)))", FakeSerial.commands)
        lab.close()
        with self.assertRaisesRegex(ConnectionError, "Not connected"):
            lab.measure(1, 2, 3)

    def test_connecting_twice_reconnects(self):
        first, second = laptop.PicoLab(), laptop.PicoLab()
        self.assertFalse(first.serial.is_open)
        self.assertTrue(second.serial.is_open)

    def test_bad_color_and_error_on_the_pico(self):
        lab = laptop.PicoLab()
        with self.assertRaises(ValueError):
            lab.measure(300, 0, 0)
        with self.assertRaisesRegex(RuntimeError, "ZeroDivisionError"):
            lab._run("1/0")

    def test_score_lights(self):
        lab = laptop.PicoLab()
        for error, command in ((0.2, "score(0)"), (0.1, "score(1)"), (0.011, "score(9)"), (0.01, "match()")):
            lab.show_score(error)
            self.assertEqual(FakeSerial.commands[-1], command)
        self.assertTrue(lab.show_score(0.005, celebrate=False))
        self.assertEqual(FakeSerial.commands[-1], "score(10)")

    def test_no_sensor(self):
        FakeSerial.sensor = 0
        with self.assertRaisesRegex(ConnectionError, "light sensor"):
            laptop.PicoLab()
        self.assertIn("trouble()", FakeSerial.commands)

    def test_frozen_pico(self):
        FakeSerial.silent = True
        with self.assertRaisesRegex(ConnectionError, "RUN button"):
            laptop.PicoLab()

    def test_check(self):
        self.assertTrue(laptop.check_pico())
        FakeSerial.name = "circuitpython"
        self.assertFalse(laptop.check_pico())
        with mock.patch.object(laptop.serial, "Serial", side_effect=OSError("busy")):
            self.assertIsNone(laptop.check_pico())


class Install(unittest.TestCase):
    """Installs a made-up firmware file on a folder that plays the Pico's drive."""

    def setUp(self):
        self.drive, folder = tempfile.mkdtemp(), tempfile.mkdtemp()
        self.firmware = b"made-up firmware" * 1000
        self.ports, self.drives = [], [self.drive]
        with open(os.path.join(folder, laptop.FIRMWARE_FILE), "wb") as f:
            f.write(self.firmware)
        for name, value in {
            "FIRMWARE_FOLDER": folder,
            "FIRMWARE_SHA256": laptop.hashlib.sha256(self.firmware).hexdigest(),
            "_ports": lambda: self.ports,
            "_install_mode_drive": lambda: self.drives[0] if self.drives else None,
            "check_pico": lambda: bool(self.ports),
        }.items():
            patch = mock.patch.object(laptop, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def install(self, board_id, **options):
        with open(os.path.join(self.drive, "INFO_UF2.TXT"), "w") as f:
            f.write("Board-ID: " + board_id)
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            return laptop.install_micropython(**options), printed.getvalue()

    def test_installs(self):
        copied = os.path.join(self.drive, laptop.FIRMWARE_FILE)

        def restart_like_a_pico():
            while not (os.path.exists(copied) and os.path.getsize(copied) == len(self.firmware)):
                time.sleep(0.05)
            self.ports.append("fake")

        threading.Thread(target=restart_like_a_pico, daemon=True).start()
        self.assertTrue(self.install("RPI-RP2")[0])
        with open(copied, "rb") as f:
            self.assertEqual(f.read(), self.firmware)

    def test_refuses_a_pico_2(self):
        done, printed = self.install("RP2350")
        self.assertFalse(done)
        self.assertIn("Pico 2", printed)
        self.assertFalse(os.path.exists(os.path.join(self.drive, laptop.FIRMWARE_FILE)))

    def test_damaged_file(self):
        with mock.patch.object(laptop, "FIRMWARE_SHA256", "something else"):
            with self.assertRaisesRegex(ValueError, "damaged"):
                self.install("RPI-RP2")

    def test_nothing_plugged_in(self):
        self.drives.clear()
        done, printed = self.install("RPI-RP2", wait=0.1)
        self.assertFalse(done)
        self.assertIn("BOOTSEL", printed)


class Notebook(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(ROOT, "self_driving_lab.ipynb"), encoding="utf-8") as f:
            self.cells = json.load(f)["cells"]

    def test_code_is_valid_and_has_no_saved_results(self):
        for cell in self.cells:
            if cell["cell_type"] == "code":
                compile("".join(cell["source"]), cell["id"], "exec")
                self.assertEqual(cell["outputs"], [], "clear the outputs before committing: they show the secret color")


if __name__ == "__main__":
    unittest.main()
