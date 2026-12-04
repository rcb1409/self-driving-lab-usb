# How it works

- [The science](#the-science): what is measured, how it is scored, how the computer learns
- [The USB connection](#the-usb-connection): what the laptop and the Pico say to each other, with the code
- [Questions](#questions) and [things to try](#things-to-try)
- [How this version differs from the paper](#how-this-version-differs-from-the-paper)

## The science

Light is cheap, fast and safe, but this has the same parts as a real self-driving lab:

| In a materials lab | Here |
| --- | --- |
| The recipe: amounts, temperature, time | Three numbers from 0 to 255: R, G, B |
| The machine that makes the sample | The RGB light |
| The instrument that measures it | The AS7341 light sensor |
| The property you want | The light pattern of the hidden target |
| The scientist who plans the next experiment | You, or the computer |

### What is measured

The sensor counts light in 8 color bands:

| Band (nm) | 410 | 440 | 470 | 510 | 550 | 583 | 620 | 670 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Looks | violet | blue-violet | blue | green | yellow-green | yellow-orange | orange-red | deep red |

These 8 numbers together are called a **spectrum**. Our red light shows up mostly at 620 nm, green at
510 nm, and blue at 440 to 470 nm.

Every measurement is done twice: once with the light off, once with it on. The difference is our light
alone, without the room light.

### How a guess is scored

1. Divide each of the 8 numbers by their total. This gives the **share** of light in each band, so
   that brightness doesn't matter, only the mix.
2. Compare with the target: take the 8 differences between the shares, ignore their signs, and
   average them.

$$\text{error} = \frac{1}{8}\sum_{i=1}^{8}\left|\frac{m_i}{\sum_j m_j} - \frac{t_i}{\sum_j t_j}\right|$$

Here $m$ is your measurement and $t$ is the target. An error of 0 is a perfect match. **0.01 or less
counts as correct.**

Example from a real board, with orange (255, 80, 0) as the target:

| You send | Error | The board shows |
| --- | --- | --- |
| Blue (0, 0, 255) | 0.218 | no score lights |
| Red (255, 0, 0) | 0.052 | some score lights |
| Orange (255, 80, 0) | 0.001 | **all ten lights and the green flash** |
| Dimmer orange (128, 40, 0) | 0.006 | also correct: same mix, less bright |

### How the computer chooses

Random search and grid search never look at the results. Bayesian optimization does.

**Bayesian optimization**, step by step:

1. Try 5 random colors to get some data.
2. Fit a model (a *Gaussian process*) to all results so far. For every possible color, it predicts the
   error **and how unsure that prediction is**.
3. Pick the color with the highest **expected improvement**. That is either a color that looks good
   (*exploit*) or one the model knows little about (*explore*).
4. Run it, add the result, and go back to 2.

This is why it sometimes tries a strange color late in a run: it is exploring.

## The USB connection

The laptop does the thinking. The Pico does the lights and the sensor. They exchange **plain text** over
the USB cable.

| Where | What runs there | How it got there |
| --- | --- | --- |
| Pico, permanent | MicroPython | Installed once (notebook Step 0c) |
| Pico, in memory | [`sdl_usb/board.py`](../sdl_usb/board.py): lights, buzzer, sensor | The notebook sends it at Step 1. It is gone when you unplug the Pico |
| Laptop | [`sdl_usb/laptop.py`](../sdl_usb/laptop.py) and the notebook | This repository |

Nothing is saved on the Pico. If it has a `main.py` of its own, Step 1 stops that program and leaves
the file alone.

### Connecting (Step 1)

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

### One experiment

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

### The code on the Pico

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

### The commands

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

### Try it yourself

Add a cell after Step 1:

```python
print(lab._run("print('Hello from the Pico!')"))   # any Python you like
print(lab._ask("measure(255, 0, 0)"))              # the full reply, with room light and gain
```

To change what the board does, edit `sdl_usb/board.py` on the laptop and run Step 1 again.

### Pins

| Pin | Connected to |
| --- | --- |
| GP28 | RGB light |
| GP6 to GP15 | The ten score lights |
| GP18 | Buzzer |
| GP0 and GP1 | Sensor, if it is in Grove 1. The other ports use other pins; the code finds the right one |

If the sensor is in Grove 4 or 5, it uses two of the score pins, and the score moves to the neighboring
lights.

## Questions

1. Why do we divide by the total before comparing two spectra? What would change if we didn't?
2. In Step 6, how many guesses did you need? What did you do after a guess got worse?
3. Which strategy found a match first? Run Step 8 again. Is the order the same? Why not?
4. Find one experiment where Bayesian optimization explored, and one where it exploited.
5. The winning color often isn't the same as the secret color. How can both be correct?
6. If each experiment took one day instead of one second, which strategy would you use? Why?

## Things to try

| Change | Where | What to look for |
| --- | --- | --- |
| A new secret color | `TARGET_SEED` in Step 6a | Are some colors harder to find? |
| Guess without hints | `hints=False` in Step 6b | How many more guesses do you need? |
| Fewer or more experiments | `N_EXPERIMENTS` in Step 7 | When does grid search catch up? |
| A stricter goal | `GOAL` in Step 5a | Does every strategy still find a match? |
| Move the sensor a little after Step 6a | Your hand | What happens to the scores, and why? |

If you change something in an earlier step, run the steps after it again.

## How this version differs from the paper

| | Baird & Sparks (2022) | This repository |
| --- | --- | --- |
| Parts | Pico W, Maker Pi Pico, AS7341 | The same |
| Connection | Wi-Fi: a web server on the Pico | **One USB cable** |
| Software on the Pico | CircuitPython | MicroPython |
| Comparing with the target | Suggests the mean absolute error, or the Fréchet distance | Mean absolute error of the shares |
| Strategies | Suggests comparing grid, random and Bayesian | All three, side by side |
| Feedback on the board | Not described | Score lights, green and red flashes, beeps |

The authors also point out a limit: mixing three lights is a simple problem, easier than most real
materials problems. That makes it good for learning, but not for judging which strategy is best
in general.

Build instructions for the authors' Wi-Fi version: S. G. Baird and T. D. Sparks, "Building a 'Hello
World' for self-driving labs: The Closed-loop Spectroscopy Lab Light-mixing demo",
[PMC10244891](https://pmc.ncbi.nlm.nih.gov/articles/PMC10244891/), and their code at
[sparks-baird/self-driving-lab-demo](https://github.com/sparks-baird/self-driving-lab-demo).
