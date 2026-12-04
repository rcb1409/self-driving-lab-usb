# Self-Driving Lab on One USB Cable

In a normal lab, a person decides what to try next. In a **self-driving lab**, a computer does: it runs
an experiment, looks at the result, and uses it to choose the next one. The goal is a good answer in **as
few experiments as possible**.

This is a small one for the classroom. The experiment is light: mix red, green and blue until a sensor
sees the same thing as a **hidden target color**.

![The whole setup, seen from the side](docs/images/setup_side_view.svg)

Everything runs over **one USB cable**: no Wi-Fi, no accounts, no passwords. It is based on
[Baird & Sparks, *Matter* (2022)](#reference).

## The experiment

![One turn of the self-driving loop](docs/images/closed_loop.svg)

1. **Decide** on a color: three numbers from 0 to 255 for red, green and blue (R, G, B).
2. **Run** it: the RGB light shows that color.
3. **Measure** it: the sensor counts the light in 8 color bands, from violet to deep red.
4. **Score** it: one number, the **error**, says how far the 8 values are from the target's.
   0 is perfect, and **0.01 or less counts as correct**. Only the mix of colors matters, not the brightness.
5. **Learn** from the score, and go again.

You play the same game **two ways**:

| | Who decides | Notebook |
| --- | --- | --- |
| **By hand** | You, with hints and the lights on the board | Steps 5 and 6 |
| **Self-driving** | The computer, with three strategies | Steps 7 to 9 |

The three strategies:

| Strategy | How it picks the next color | Learns from results? |
| --- | --- | --- |
| **Random search** | Any color | No |
| **Grid search** | Evenly spaced colors, in a fixed order | No |
| **Bayesian optimization** | The color that promises the biggest improvement | **Yes** |

## The parts

![The board from above, with labels](docs/images/board_map.svg)

| Part | What it does |
| --- | --- |
| **Raspberry Pi Pico WH** (green) | The small computer |
| **Cytron Maker Pi Pico** (purple) | Holds the Pico. Has the RGB light, the small lights and the buzzer |
| **AS7341 light sensor** (small, black) | Measures light in 8 color bands |
| **Sensor cable** | Connects the sensor to a Grove port on the purple board |
| **USB cable** (micro-USB) | Power and messages between the laptop and the Pico |
| **Tape, and a box or stand** | Holds the sensor above the light |

## Quick start

**1. Get the files.** On the GitHub page, click **Code**, then **Download ZIP**, and unzip it.

**2. Connect the hardware.**

- Plug the sensor cable into the sensor and into any **Grove** port on the purple board.
- Tape the sensor about **3 inches (8 cm)** above the RGB light, with its chip side facing the light.
- Plug the USB cable into the Pico and your laptop.

**3. Open the notebook.** The first start downloads what it needs and takes a few minutes.

| Your laptop | What to do |
| --- | --- |
| **Mac** | Double-click `start_mac.command` |
| **Windows** | Double-click `start_windows.bat` |
| **Linux** | Run `bash start_mac.command` in this folder |

**4. Run the cells from the top**, one at a time, with **Shift + Enter**. The notebook explains each step.
If the Pico is new, Step 0 installs MicroPython on it, the one thing it needs.

More detail, with pictures: [Setup guide](docs/setup_guide.md).

## What the lights mean

| Light | Meaning |
| --- | --- |
| Small green light on the Pico | The notebook is connected |
| Big RGB light | The color being tested |
| Row of 10 small lights | The score: more lights = closer to the target |
| **RGB flashes green 3 times**, rising beeps | **Correct: a match!** |
| RGB flashes red 3 times, low beeps | Something is wrong: read the message in the notebook |

## What to expect

The best error in three runs on one real board, with the same hidden color and 20 experiments per
strategy. Correct means 0.01 or less.

| Strategy | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- |
| Random search | 0.0149 | 0.0159 | 0.0218 |
| Grid search | 0.0151 | 0.0165 | 0.0209 |
| **Bayesian optimization** | **0.0056** | **0.0044** | **0.0029** (30 experiments) |

Only the strategy that learns found a match here. Your results will differ: it starts with random
colors, so luck plays a part.

## If something doesn't work

1. Press **RUN** on the purple board, or unplug the USB cable and plug it back in. Wait 5 seconds.
2. In the notebook, choose **Kernel → Restart Kernel**.
3. Run the cells again from the top.

Still stuck? The [Setup guide](docs/setup_guide.md#troubleshooting) lists each message and what to do.

## Go deeper

- **[Setup guide](docs/setup_guide.md)**: connecting and aiming, each kind of laptop, a new Pico,
  troubleshooting.
- **[How it works](docs/how_it_works.md)**: the scoring, how the computer learns, what travels over the
  USB cable, and questions and experiments to try.

## What is in this repository

```
self-driving-lab-usb/
├── self_driving_lab.ipynb    the notebook: start here
├── start_mac.command         opens the notebook on a Mac (and Linux)
├── start_windows.bat         opens the notebook on Windows
├── requirements.txt          the Python packages it uses
├── sdl_usb/
│   ├── laptop.py             runs on the laptop: finds the Pico, sends commands
│   └── board.py              runs on the Pico: lights, buzzer, sensor
├── docs/                     the two guides and the pictures
└── tests/                    checks that run without a board
```

You never copy files onto the Pico by hand: the notebook sends `board.py` each time it connects.

## Reference

S. G. Baird and T. D. Sparks, "What is a minimal working example for a self-driving laboratory?",
*Matter* 5(12), 4170-4178 (2022).
[doi.org/10.1016/j.matt.2022.11.007](https://doi.org/10.1016/j.matt.2022.11.007)
([ScienceDirect](https://www.sciencedirect.com/science/article/pii/S2590238522006385))

The authors' version uses the same parts over Wi-Fi. This one uses a USB cable instead.
