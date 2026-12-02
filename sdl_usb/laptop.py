"""Runs ON THE LAPTOP: controls the Pico W through its USB cable. No Wi-Fi, no password.

    check_pico()                      # is MicroPython on the board?
    install_micropython()             # if not: download it and put it there
    lab = PicoLab()                   # finds the board by itself
    readings = lab.measure(255, 0, 0) # 8 sensor readings
    lab.show_score(0.02)              # lights up the score meter
    lab.close()

How it works: MicroPython listens for Python code on the USB port. We send it
board.py once, then one short line such as "measure(255, 0, 0)" per experiment.
Nothing is saved on the Pico, and any main.py already on it is left alone.
"""

import glob
import hashlib
import json
import math
import os
import string
import sys
import time
import urllib.request

import serial
from serial.tools import list_ports

CHANNELS = ["ch410", "ch440", "ch470", "ch510", "ch550", "ch583", "ch620", "ch670"]
RASPBERRY_PI, DEBUG_PROBE = 0x2E8A, 0x000C  # USB ID numbers
GOOD_SIGNAL = 500  # counts; the readings jitter by about 3 counts, so this keeps errors under 1%

# MicroPython for the Pico W / Pico WH, from https://micropython.org/download/RPI_PICO_W/
FIRMWARE_FILE = "RPI_PICO_W-20260824-v1.29.0.uf2"
FIRMWARE_URL = "https://micropython.org/resources/firmware/" + FIRMWARE_FILE
FIRMWARE_SHA256 = "f918c0a082c6daf53e27998b7f990ba5f065db2e298b21a34024532a20786794"
PACKAGE_FOLDER = os.path.dirname(os.path.abspath(__file__))
BOARD_CODE = os.path.join(PACKAGE_FOLDER, "board.py")
FIRMWARE_FOLDER = os.path.join(os.path.dirname(PACKAGE_FOLDER), "firmware")

_open_lab = None  # so that running the "connect" cell twice just reconnects


def _install_mode_drive():
    """The Pico shows up as a USB drive when it was plugged in with BOOTSEL held down."""
    if sys.platform == "win32":
        drives = [f"{letter}:\\" for letter in string.ascii_uppercase[2:]]
    else:
        drives = [d for place in ("/Volumes/", "/media/*/", "/run/media/*/") for d in glob.glob(place + "RP*")]
    return next((d for d in drives if os.path.exists(os.path.join(d, "INFO_UF2.TXT"))), None)


def _ports():
    return [p.device for p in list_ports.comports() if p.vid == RASPBERRY_PI and p.pid != DEBUG_PROBE]


def find_port():
    ports = _ports()
    if len(ports) == 1:
        return ports[0]
    if ports:
        raise ConnectionError(f"More than one Pico found: {ports}. Choose one: PicoLab(port={ports[0]!r})")
    if _install_mode_drive():
        raise ConnectionError(
            "The Pico is plugged in, but in install mode (it shows up as a drive). If it is new, run "
            "Step 0c to install MicroPython. If not, unplug it and plug it back in WITHOUT holding BOOTSEL.")
    raise ConnectionError(
        "No Pico found. Check that the cable is pushed in at both ends, and try another cable: some "
        "only carry power. If it is still not found, it may need MicroPython: run Step 0c.")


# ---------------- Talking to MicroPython (its "raw REPL" mode) ----------------
class _Connection:
    def __init__(self, port):
        self.port = port
        try:
            self.serial = serial.Serial(self.port, 115200, timeout=0.1, write_timeout=5, exclusive=True)
        except (serial.SerialException, OSError) as e:
            raise ConnectionError(
                f"Found the Pico at {self.port}, but could not open it. Is another program using it "
                f"(Thonny, or another notebook)? Close it and run this again.\n({e})") from None

    def _read_until(self, ending, timeout):
        data, end = b"", time.monotonic() + timeout
        while not data.endswith(ending):
            data += self.serial.read(1)
            if time.monotonic() > end:
                raise TimeoutError(f"No answer from the Pico (last heard: {data[-80:]!r})")
        return data[:-len(ending)]

    def _enter(self, restart=False):
        """Stop whatever the Pico is doing and make it listen to us."""
        for attempt in range(4):
            try:
                self.serial.write(b"\r\x03\x03")  # Ctrl-C: stop the running program
                time.sleep(0.2)
                self.serial.reset_input_buffer()
                self.serial.write(b"\r\x01")      # Ctrl-A: raw mode
                self._read_until(b"raw REPL; CTRL-B to exit\r\n>", 2)
                if restart:
                    self.serial.write(b"\x04")    # Ctrl-D: start fresh (skips main.py)
                    self._read_until(b"raw REPL; CTRL-B to exit\r\n>", 5)
                self._in_sync = True
                return
            except TimeoutError:
                pass
        raise ConnectionError(
            "The Pico is plugged in but doesn't answer. Press the RUN button on the purple board (or unplug "
            "the cable and plug it back in), wait 5 seconds, and run this again. If that doesn't help, "
            "install MicroPython: run Step 0c.")

    def _leave(self):
        """Back to MicroPython's normal prompt. Let it finish talking before the port closes."""
        self.serial.write(b"\r\x02")
        self.serial.flush()
        time.sleep(0.2)
        self.serial.reset_input_buffer()

    def _run(self, code, timeout=15):
        """Run code on the Pico and return what it printed."""
        if not self.serial.is_open:
            raise ConnectionError("Not connected. Run the connect step (Step 1) again.")
        try:
            if not self._in_sync:  # the last command was interrupted (Stop button)
                self._enter()
            self._in_sync = False
            code = code.encode()
            for i in range(0, len(code), 256):
                self.serial.write(code[i:i + 256])
                time.sleep(0.01)
            self.serial.write(b"\x04")
            self._read_until(b"OK", 5)
            output = self._read_until(b"\x04", timeout)
            error = self._read_until(b"\x04", 5)
            self._read_until(b">", 5)
            self._in_sync = True
        except (serial.SerialException, OSError) as e:
            if isinstance(e, (TimeoutError, ConnectionError)):
                raise
            self.serial.close()
            raise ConnectionError(
                "Lost the Pico: was the cable unplugged? Plug it back in and run Step 1 again.") from None
        if error:
            raise RuntimeError("The Pico reported a problem:\n" + error.decode(errors="replace").strip())
        return output.decode()

    def _ask(self, expression):
        return json.loads(self._run(f"print(json.dumps({expression}))"))


# ---------------- Checking for MicroPython, and installing it ----------------
def check_pico():
    """Say whether a Pico is plugged in and has MicroPython.

    Returns True if it is ready, False if it needs MicroPython (or is not plugged in),
    and None if we can't tell because another program is using it.
    """
    if _open_lab:
        print("READY: the notebook is already connected to the Pico, so MicroPython is installed.")
        return True
    ports = _ports()
    if not ports:
        if _install_mode_drive():
            print("NOT INSTALLED: the Pico is plugged in and in install mode.\nRun Step 0c to install MicroPython.")
        else:
            print("NO PICO FOUND. Check that the cable is pushed in at both ends, and try another cable: some\n"
                  "only carry power. If the Pico is new, or has a different program on it, run Step 0c.")
        return False
    try:
        connection = _Connection(find_port())
    except ConnectionError as e:  # in use by another program, or more than one Pico
        print("CAN'T CHECK:", e)
        return None
    try:
        connection._enter()
        name, version, board, files = json.loads(connection._run(
            "import sys, os, json\n"
            "print(json.dumps([sys.implementation.name, '.'.join(str(v) for v in sys.implementation[1][:3]),"
            " getattr(sys.implementation, '_machine', '?'), os.listdir('/')]))"))
        connection._leave()
    except (ConnectionError, RuntimeError, TimeoutError, ValueError) as e:
        print("NOT READY:", e)
        return False
    finally:
        connection.serial.close()
    if name != "micropython":
        print(f"NOT INSTALLED: this board runs {name}, not MicroPython. Run Step 0c.")
        return False
    print(f"READY: MicroPython {version} is installed on this board ({board}).")
    print("Files saved on the Pico:", ", ".join(files) or "none", "(this demo needs none)")
    return True


def _get_firmware():
    """Return the MicroPython file, downloading it the first time."""
    path = os.path.join(FIRMWARE_FOLDER, FIRMWARE_FILE)
    if not os.path.exists(path):
        print("Downloading", FIRMWARE_URL)
        try:
            with urllib.request.urlopen(FIRMWARE_URL, timeout=60) as reply:
                data = reply.read()
        except OSError as e:
            raise ConnectionError(
                f"Could not download MicroPython ({e}).\nDownload it with your browser from {FIRMWARE_URL}\n"
                f"put the file in {FIRMWARE_FOLDER}\nand run this again.") from None
    else:
        with open(path, "rb") as f:
            data = f.read()
    if hashlib.sha256(data).hexdigest() != FIRMWARE_SHA256:
        raise ValueError(f"The file {FIRMWARE_FILE} is damaged or incomplete. Delete it from {FIRMWARE_FOLDER} "
                         "if it is there, and run this again.")
    if not os.path.exists(path):
        os.makedirs(FIRMWARE_FOLDER, exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)
    return data


def _wait_for(check, seconds):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        found = check()
        if found:
            return found
        time.sleep(0.5)
    return None


def install_micropython(reinstall=False, wait=90):
    """Put MicroPython on a Pico W / WH. Does nothing if it is already there.

    reinstall=True installs it again anyway. Files saved on the Pico are normally kept.
    """
    ready = check_pico()
    if ready is None:
        return False
    if ready:
        if not reinstall:
            print("Nothing to install. Go on to Step 1.")
            return True
        if _open_lab:
            _open_lab.close()
        connection = _Connection(find_port())
        connection._enter()
        connection.serial.write(b"import machine; machine.bootloader()\x04")  # go to install mode
        time.sleep(1)
        try:
            connection.serial.close()
        except (serial.SerialException, OSError):
            pass  # the Pico has already left
        _wait_for(_install_mode_drive, 15)
    firmware = _get_firmware()

    if not _install_mode_drive():
        print("\nPut the Pico in install mode now:\n"
              "  1. Unplug the USB cable from your laptop.\n"
              "  2. Hold down the small white BOOTSEL button on the Pico.\n"
              "  3. Keep holding it while you plug the cable back in. Then let go.\n"
              f"Waiting for it (up to {wait} seconds)...", flush=True)
    drive = _wait_for(_install_mode_drive, wait)
    if not drive:
        print("The Pico did not show up in install mode. Try again, or try another cable.")
        return False
    try:
        with open(os.path.join(drive, "INFO_UF2.TXT")) as f:
            if "RPI-RP2" not in f.read():
                print("This is not a Pico W / WH (it looks like a Pico 2), so it needs a different file.\n"
                      "Get it from https://micropython.org/download/ and drag it onto the Pico's drive.")
                return False
        print("Installing MicroPython. Don't unplug the Pico...", flush=True)
        with open(os.path.join(drive, FIRMWARE_FILE), "wb") as f:
            f.write(firmware)
            f.flush()
            os.fsync(f.fileno())
    except PermissionError:
        print(f"Your computer did not allow writing to {drive}. If it asked for permission to use a removable\n"
              f"volume, allow it and run this again. Or drag {FIRMWARE_FILE} onto that drive yourself.")
        return False
    except OSError:
        pass  # normal: the Pico restarts, and its drive vanishes, as soon as it has the whole file
    if not _wait_for(_ports, 30):
        print("The Pico did not come back. Unplug it, plug it in again and run Step 0b.")
        return False
    time.sleep(2)  # the first start takes a moment
    return check_pico()


# ---------------- The lab ----------------
class PicoLab(_Connection):
    def __init__(self, port=None):
        global _open_lab
        if _open_lab:
            _open_lab.close()
        super().__init__(port or find_port())
        try:
            self._enter(restart=True)
            with open(BOARD_CODE) as f:
                self._run(f.read())
            self.grove = self._ask("grove")
            if not self.grove:
                self._run("trouble()")
                raise ConnectionError(
                    "The Pico works, but it can't find the light sensor. Push the sensor cable in firmly "
                    "at both ends, then run this again.")
            self._run("hello()")
        except BaseException:
            self.serial.close()
            raise
        _open_lab = self

    # ---------------- What the notebook uses ----------------
    def measure(self, R, G, B, hidden=False):
        """Show a color and return the 8 sensor readings, with the room light subtracted.

        hidden=True turns the light off again right after the measurement.
        """
        R, G, B = int(R), int(G), int(B)
        if not all(0 <= v <= 255 for v in (R, G, B)):
            raise ValueError(f"R, G and B must be between 0 and 255, not {(R, G, B)}")
        return self._ask(f"measure({R}, {G}, {B}, {bool(hidden)})")["readings"]

    def aim(self, seconds=60):
        """Help point the sensor: the small lights climb as it sees the RGB light better.

        Ends when the signal has been good for a moment, then sets the sensor's
        sensitivity. Returns True if the sensor is ready.
        """
        self._ask("calibrate()")
        good, end = 0, time.monotonic() + seconds
        while good < 4 and time.monotonic() < end:
            result = self._ask("measure(255, 255, 255)")
            signal = max(result["readings"]) * 2 ** (10 - result["gain"])  # as if at full gain
            lights = round(1 + 9 * math.log(max(signal, 1) / 10) / math.log(GOOD_SIGNAL / 10))
            self.meter(max(0, min(10, lights)))
            good = good + 1 if signal >= GOOD_SIGNAL else 0
            print(f"\rSignal: {signal:6d}   (want {GOOD_SIGNAL} or more)   ", end="", flush=True)
            time.sleep(0.2)
        print()
        result = self._ask("calibrate()")
        signal = max(result["readings"])
        print(f"Our light: {signal} counts   Room light: {max(result['room'])} counts   "
              f"Sensor gain: {2 ** (result['gain'] - 1):g}x")
        if signal >= GOOD_SIGNAL:
            self.meter(10)
            print("GOOD: the sensor sees the RGB light clearly. Don't move it from now on.")
            return True
        self.show("trouble")
        print("TOO WEAK: point the sensor at the RGB light, move it closer, or shade it from "
              "the room light. Then run this again.")
        return False

    def show_score(self, error, goal=0.01, celebrate=True):
        """Light 0 to 10 small lights: the lower the error, the more lights. Returns True on a match."""
        matched = error <= goal
        if matched:
            self._run("match()" if celebrate else "score(10)")
        else:  # error 10x the goal -> 1 light, close to the goal -> 9 lights
            self._run(f"score({max(0, min(9, round(10 - 9 * math.log10(error / goal))))})")
        return matched

    def show(self, what):
        """Play one light signal: 'hello', 'match' or 'trouble'."""
        if what not in ("hello", "match", "trouble"):
            raise ValueError("Choose 'hello', 'match' or 'trouble'")
        self._run(what + "()")

    def light(self, R, G, B):
        """Just set the RGB light, without measuring."""
        self._run(f"set_rgb({int(R)}, {int(G)}, {int(B)})")

    def meter(self, n):
        """Just light the first n of the 10 small lights."""
        self._run(f"score({int(n)})")

    def close(self):
        """Turn everything off and let go of the USB port."""
        global _open_lab
        if _open_lab is self:
            _open_lab = None
        if self.serial.is_open:
            try:
                self._run("all_off()")
                self._leave()
            except Exception:
                pass  # already unplugged
            self.serial.close()
