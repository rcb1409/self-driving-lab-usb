# How it works

The laptop does the thinking. The Pico does the lights and the sensor. They exchange **plain text** over
the USB cable.

| Where | What runs there | How it got there |
| --- | --- | --- |
| Pico, permanent | MicroPython | Installed once (notebook Step 0c) |
| Pico, in memory | [`sdl_usb/board.py`](../sdl_usb/board.py): lights, buzzer, sensor | The notebook sends it at Step 1. It is gone when you unplug the Pico |
| Laptop | [`sdl_usb/laptop.py`](../sdl_usb/laptop.py) and the notebook | This repository |

Nothing is saved on the Pico. If it has a `main.py` of its own, Step 1 stops that program and leaves
the file alone.

## Connecting (Step 1)

MicroPython has a mode made for programs, called the *raw REPL*: it reads Python code from the
USB cable, runs it, and prints the result.

```mermaid
sequenceDiagram
    participant L as Laptop (laptop.py)
    participant P as Pico (MicroPython)
    L->>P: Ctrl-C (stop what you are running)
    L->>P: Ctrl-A (go to raw REPL mode)
    P-->>L: raw REPL, CTRL-B to exit
    L->>P: Ctrl-D (restart clean, skip main.py)
    P-->>L: raw REPL, CTRL-B to exit
    L->>P: the whole text of board.py
    P-->>L: OK
    Note over P: now knows measure(), score(), match(), ...
```

## One experiment

```mermaid
sequenceDiagram
    participant N as Notebook
    participant L as laptop.py
    participant P as Pico (board.py)
    N->>L: lab.measure(255, 0, 0)
    L->>P: print(json.dumps(measure(255, 0, 0, False)))
    Note over P: light off, read the room<br/>light on, read again<br/>subtract
    P-->>L: one line of text with the numbers
    L-->>N: a list of 8 numbers
    N->>L: lab.show_score(error)
    L->>P: score(4), or match() if correct
```

The line that comes back looks like this. It is a real reply to pure red, recorded before the sensor was
aimed, so the numbers are small:

```json
{"readings": [1, 0, 0, 0, 0, 20, 31, 0],
 "room": [394, 764, 909, 1430, 3892, 3579, 4523, 1130],
 "gain": 10}
```

| Field | Meaning |
| --- | --- |
| `readings` | Our light only, in the 8 bands from 410 to 670 nm. Red shows up at 583 and 620 nm |
| `room` | The room light, measured with our light off |
| `gain` | The sensor's sensitivity setting, from 0 (0.5x) to 10 (512x) |

## The code on the Pico

The heart of `measure()` in `board.py`, simplified:

```python
score(0)                  # small lights off, so they don't disturb the sensor
set_rgb(0, 0, 0)          # RGB light off
room = read_channels()    # read the room light
set_rgb(r, g, b)          # show the color
light = read_channels()   # read again
# send back: light - room
```

If the sensor gets too much light, `measure()` lowers the gain and repeats the measurement by itself.

Each reading adds up light for 100 ms. Lamps flicker 100 or 120 times a second, depending on the
country, and 100 ms covers a whole number of flickers in both cases, so they cancel out.

## The commands

In the notebook, `lab` is the connected board:

| You write | What happens |
| --- | --- |
| `lab.measure(R, G, B)` | Shows the color and returns the 8 readings |
| `lab.aim()` | Helps you aim the sensor, then sets its sensitivity |
| `lab.show_score(error)` | Lights 0 to 10 small lights. On a match, plays the green flash |
| `lab.show("match")` | Plays a signal: `"hello"`, `"match"` or `"trouble"` |
| `lab.light(R, G, B)` | Sets the RGB light without measuring |
| `lab.meter(n)` | Turns on the first `n` small lights |
| `lab.close()` | Turns everything off and lets go of the USB port |

## Try it yourself

Add a cell after Step 1:

```python
print(lab._run("print('Hello from the Pico!')"))   # any Python you like
print(lab._ask("measure(255, 0, 0)"))              # the full reply, with room light and gain
```

To change what the board does, edit `sdl_usb/board.py` on the laptop and run Step 1 again.

## Pins

| Pin | Connected to |
| --- | --- |
| GP28 | RGB light |
| GP6 to GP15 | The ten score lights |
| GP18 | Buzzer |
| GP0 and GP1 | Sensor, if it is in Grove 1. The other ports use other pins; the code finds the right one |

If the sensor is in Grove 4 or 5, it uses two of the score pins, and the score moves to the neighboring
lights.
