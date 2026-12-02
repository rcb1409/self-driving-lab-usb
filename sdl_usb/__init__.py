"""A self-driving lab on one USB cable.

laptop.py   runs on your laptop: finds the Pico, sends it commands, reads the answers
board.py    runs on the Pico: drives the lights and the buzzer, reads the light sensor
"""

from .laptop import CHANNELS, PicoLab, check_pico, install_micropython

__all__ = ["CHANNELS", "PicoLab", "check_pico", "install_micropython"]
