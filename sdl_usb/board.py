"""Runs ON the Pico W (MicroPython). You never copy this file yourself:
laptop.py sends it over the USB cable every time the notebook connects.

Board: Cytron Maker Pi Pico + AS7341 light sensor on any Grove port.
  GP28       big RGB light   the experiment (and green/red flashes)
  GP6-GP15   10 small lights the score meter
  GP18       buzzer          (has a mute switch next to it)
"""

import json  # used by the commands laptop.py sends
import sys
import time

import machine
import neopixel
from machine import PWM, Pin, SoftI2C

# The published SDL-Demo program starts a watchdog that reboots the board after 8 s
# unless it is fed. If that program was running before us, switch the watchdog off.
if "RP2040" in getattr(sys.implementation, "_machine", ""):
    machine.mem32[0x40058000 + 0x3000] = 1 << 30

# ---------------- Find the AS7341 light sensor ----------------
GROVE = ((0, 1), (2, 3), (4, 5), (6, 7), (8, 9), (26, 27))  # (SDA, SCL) of Grove 1..6
ADDR = 0x39


def find_sensor():
    for number, (sda, scl) in enumerate(GROVE, 1):
        for p in (sda, scl):
            Pin(p, Pin.IN, Pin.PULL_UP)
        try:
            bus = SoftI2C(sda=Pin(sda), scl=Pin(scl), freq=100000, timeout=5000)
            if bus.readfrom_mem(ADDR, 0x92, 1)[0] >> 2 == 0x09:  # the AS7341's ID
                return bus, number
        except OSError:
            pass
        for p in (sda, scl):
            Pin(p, Pin.IN, None)
    return None, 0


i2c, grove = find_sensor()

# ---------------- Lights and buzzer ----------------
rgb = neopixel.NeoPixel(Pin(28), 1)
_used = GROVE[grove - 1] if grove else ()
meter = [Pin(p, Pin.OUT, value=0) for p in [p for p in range(2, 16) if p not in _used][-10:]]
shown = (0, 0, 0)  # the color of the latest experiment
try:
    ready_light = Pin("LED", Pin.OUT)  # small green light on the Pico W itself
except Exception:
    ready_light = None


def set_rgb(r, g, b):
    rgb[0] = (r, g, b)
    rgb.write()


def score(n):
    """Turn on the first n of the 10 small lights."""
    for i, p in enumerate(meter):
        p.value(1 if i < n else 0)


def beep(freq, ms):
    pwm = PWM(Pin(18))
    pwm.freq(freq)
    pwm.duty_u16(20000)
    time.sleep_ms(ms)
    pwm.duty_u16(0)
    pwm.deinit()
    Pin(18, Pin.OUT, value=0)


def hello():
    """Connected: the small lights sweep once."""
    if ready_light:
        ready_light.value(1)
    for n in list(range(11)) + list(range(9, -1, -1)):
        score(n)
        time.sleep_ms(40)


def match():
    """Correct: all small lights on, 3 green flashes, rising beeps."""
    score(10)
    for freq in (1047, 1319, 1568):
        set_rgb(0, 80, 0)
        beep(freq, 150)
        set_rgb(0, 0, 0)
        time.sleep_ms(120)
    set_rgb(*shown)


def trouble():
    """Something is wrong: 3 red flashes, low beeps."""
    score(0)
    for _ in range(3):
        set_rgb(80, 0, 0)
        beep(220, 200)
        set_rgb(0, 0, 0)
        time.sleep_ms(150)


def all_off():
    set_rgb(0, 0, 0)
    score(0)
    if ready_light:
        ready_light.value(0)


# ---------------- AS7341 driver ----------------
# The chip has 8 color channels but only 6 converters, so it reads in two halves.
# These 20 numbers per half say which light detector goes to which converter.
SMUX_LOW = b"\x30\x01\x00\x00\x00\x42\x00\x00\x50\x00\x00\x00\x20\x04\x00\x30\x01\x50\x00\x06"
SMUX_HIGH = b"\x00\x00\x00\x40\x02\x00\x10\x03\x50\x10\x03\x00\x00\x00\x24\x00\x00\x50\x00\x06"
ATIME, ASTEP = 59, 599  # 60 * 600 * 2.78 us = 100 ms: cancels 50/60 Hz lamp flicker
FULL_SCALE = 36000      # highest possible count with these settings
gain = 10               # 0 = 0.5x, 1 = 1x, 2 = 2x, ... 10 = 512x; lowered when too bright


def _write(reg, *values):
    i2c.writeto_mem(ADDR, reg, bytes(values))


def _read(reg):
    return i2c.readfrom_mem(ADDR, reg, 1)[0]


def _wait(reg, bit, value):
    start = time.ticks_ms()
    while (_read(reg) >> bit) & 1 != value:
        if time.ticks_diff(time.ticks_ms(), start) > 1000:
            raise OSError("the light sensor stopped answering")
        time.sleep_ms(1)


def sensor_setup():
    _write(0x80, 0x01)                           # power on
    time.sleep_ms(5)
    _write(0xA9, 0x10)                           # sensor board's own white LED: off
    _write(0x70, 0x08)
    _write(0x74, 0x00)
    _write(0xA9, 0x00)
    _write(0x81, ATIME)
    _write(0xCA, ASTEP & 0xFF, ASTEP >> 8)


def read_channels():
    """Return (8 counts from 410 to 670 nm, too_bright)."""
    _write(0xAA, gain)
    counts, too_bright = [], False
    for smux in (SMUX_LOW, SMUX_HIGH):
        _write(0x80, 0x01)                       # stop measuring
        _write(0xAF, 0x10)                       # "load a new detector map"
        for reg, value in enumerate(smux):
            _write(reg, value)
        _write(0x80, 0x11)
        _wait(0x80, 4, 0)
        _write(0x80, 0x03)                       # start measuring
        time.sleep_ms(100)
        _wait(0xA3, 6, 1)
        data = i2c.readfrom_mem(ADDR, 0x94, 13)  # status, then 6 two-byte counts
        half = [data[1 + 2 * i] | data[2 + 2 * i] << 8 for i in range(6)]
        counts += half[:4]
        too_bright = too_bright or bool(data[0] & 0x80) or max(half[:4]) >= FULL_SCALE
    _write(0x80, 0x01)
    return counts, too_bright


# ---------------- The experiment ----------------
def measure(r, g, b, hidden=False):
    """Light off: read the room. Light on: read again. The difference is our light."""
    global gain, shown
    score(0)  # so the small lights don't disturb the sensor
    while True:
        set_rgb(0, 0, 0)
        time.sleep_ms(5)
        room, bright1 = read_channels()
        set_rgb(r, g, b)
        time.sleep_ms(5)
        light, bright2 = read_channels()
        if not (bright1 or bright2):
            break
        if gain == 0:
            raise ValueError("too much light on the sensor, even at its lowest gain")
        gain -= 1  # too bright: make the sensor less sensitive and repeat
    shown = (0, 0, 0) if hidden else (r, g, b)
    set_rgb(*shown)
    return {"readings": [max(0, x - y) for x, y in zip(light, room)], "room": room, "gain": gain}


def calibrate():
    """Pick the highest gain that leaves headroom with the light at full white."""
    global gain
    score(0)
    set_rgb(255, 255, 255)
    time.sleep_ms(5)
    gain = 10
    while gain > 0:
        counts, too_bright = read_channels()
        if not too_bright and max(counts) < 0.6 * FULL_SCALE:
            break
        gain -= 1
    result = measure(255, 255, 255)
    set_rgb(0, 0, 0)
    return result


if i2c:
    sensor_setup()
