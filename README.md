# Self-Driving Lab on One USB Cable

A small self-driving lab for the classroom. A computer mixes red, green and blue light, a sensor
measures the result, and the computer uses each measurement to choose the next mix, until it
matches a hidden color.

![The whole setup, seen from the side](docs/images/setup_side_view.svg)

Everything runs over **one USB cable**: no Wi-Fi, no accounts, no passwords.

It is based on S. G. Baird and T. D. Sparks, *What is a minimal working example for a
self-driving laboratory?*, Matter 5, 4170-4178 (2022),
[doi.org/10.1016/j.matt.2022.11.007](https://doi.org/10.1016/j.matt.2022.11.007)
([ScienceDirect page](https://www.sciencedirect.com/science/article/pii/S2590238522006385)).

## The experiment in one minute

- There is a **hidden target** color. You only know how the sensor sees it: 8 numbers.
- Each experiment sends one color (R, G, B), measures it, and gives it a **score**.
- You play it **two ways**:

| | Who chooses the next color | Where |
| --- | --- | --- |
| **By hand** | You, with hints and the lights on the board | Notebook, Steps 5 and 6 |
| **Self-driving** | The computer: random search, grid search, Bayesian optimization | Notebook, Steps 7 to 9 |

The board answers with light: ten small lights show how close you are, and the RGB light
**flashes green when the color is correct**.

## Quick start

**1. Get the files.** On the GitHub page, click **Code**, then **Download ZIP**, and unzip it.

**2. Connect the hardware.** Put the sensor cable into any Grove port, and the USB cable into the Pico
and your laptop. Pictures: [docs/hardware_setup.md](docs/hardware_setup.md).

**3. Open the notebook.**

| Your laptop | What to do |
| --- | --- |
| **Mac** | Double-click `start_mac.command` |
| **Windows** | Double-click `start_windows.bat` |
| **Linux** | Run `bash start_mac.command` in this folder |

The first start downloads what it needs and takes a few minutes. If your laptop blocks the file, see
[docs/software_setup.md](docs/software_setup.md).

**4. Run the cells from the top**, one at a time, with **Shift + Enter**. The notebook explains each
step, checks the Pico, and installs MicroPython on it if it is new.

## Guides

| Read this | For |
| --- | --- |
| [Hardware setup](docs/hardware_setup.md) | The parts, connecting them, aiming the sensor |
| [Software setup](docs/software_setup.md) | Opening the notebook on Mac, Windows and Linux; setting up a new Pico |
| [The experiment](docs/experiment.md) | The science: what is measured, how it is scored, how the computer chooses. Questions for students |
| [How it works](docs/how_it_works.md) | What the laptop sends to the Pico and what comes back, with the code |
| [Troubleshooting](docs/troubleshooting.md) | What each message means and what to do |
| [Instructor guide](docs/instructor_guide.md) | Preparing the boards, a class plan, what results to expect |

## What is in this repository

```
self-driving-lab-usb/
├── self_driving_lab.ipynb    the notebook: start here
├── start_mac.command         opens the notebook on a Mac
├── start_windows.bat         opens the notebook on Windows
├── requirements.txt          the Python packages it uses
├── sdl_usb/
│   ├── laptop.py             runs on the laptop: finds the Pico, sends commands
│   └── board.py              runs on the Pico: lights, buzzer, sensor
├── docs/                     the guides and diagrams
├── firmware/                 MicroPython is downloaded here when needed
└── tests/                    checks that run without a board
```

You never copy files onto the Pico by hand: the notebook sends `board.py` each time it connects.
