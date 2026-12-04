# Setup guide

From the parts on the table to a running notebook. No soldering and no tools.

1. [Connect the hardware](#1-connect-the-hardware)
2. [Open the notebook](#2-open-the-notebook)
3. [Set up the Pico](#3-set-up-the-pico-once-per-board) (once per board)
4. [Troubleshooting](#troubleshooting)

## 1. Connect the hardware

![The kit: sensor on the left, board with the Pico in the middle, USB cable and adapter](images/kit_photo.jpg)

You also need tape and a box or stand for the sensor, and a USB-C adapter if your laptop has no USB-A port.
The paper puts the cost at under 100 US dollars and has a
[parts list](http://www.adafruit.com/wishlists/553992).

1. **Put the Pico into the purple board**, if it isn't already. The Pico's USB socket points to the
   edge of the board next to the RGB light. Press evenly until it sits flat.
2. **Connect the sensor.** The small plug goes into the sensor, the larger one into any **Grove**
   port on the purple board. Each plug fits only one way round: don't force it.
3. **Connect the USB cable** to the Pico, then to your laptop. Use a cable that carries data: some
   only charge.

### Place the sensor

- Put the sensor about **3 inches (8 cm)** above the RGB light, the white square marked **RGB**.
- The **chip side** of the sensor, the side with the parts on it, faces the light.
- **Tape it so that it can't move.** If it moves after you measured the target, the scores are no
  longer correct.
- Don't let the back of the sensor touch metal parts of the purple board.
- The light is bright. Don't stare into it.

You don't have to get it perfect by eye. **Step 3** of the notebook helps: the row of small lights
climbs as you aim better, and the notebook says **GOOD** when it is right.

## 2. Open the notebook

The launcher installs [uv](https://docs.astral.sh/uv/), a small tool that gets Python and the packages,
and then opens the notebook in your browser. The first start needs internet and takes a few
minutes. **Keep the launcher's window open** while you work; closing it stops the notebook.

The launchers are tested on Mac, Windows and Linux. A real board has only been used with a Mac so far.

### Mac

Double-click `start_mac.command`.

If macOS says it can't be opened: open the **Terminal** app, type `bash ` (with a space after it),
drag `start_mac.command` into the window, and press Return.

### Windows

Unzip the folder first: it doesn't work from inside the ZIP. Then double-click `start_windows.bat`. If
Windows shows a blue warning, click **More info**, then **Run anyway**.

The Pico needs no driver on Windows 10 or 11.

### Linux

```bash
bash start_mac.command
```

If the notebook says it could not open the Pico, your user needs permission for USB serial ports. On
Ubuntu and Debian, run this, then log out and in again:

```bash
sudo usermod -aG dialout $USER
```

### Without the launcher

With Python 3.10 or newer already installed, run these in this folder:

```bash
pip install -r requirements.txt
```

```bash
jupyter lab self_driving_lab.ipynb
```

## 3. Set up the Pico (once per board)

The Pico needs one thing installed: **MicroPython**, a small Python that understands the commands the
notebook sends. It stays on the Pico when you unplug it. No other file is needed.

**From the notebook (recommended):** Step 0b checks the Pico. If it says **NOT INSTALLED**, run Step
0c, which downloads MicroPython and copies it over. A brand-new Pico is usually ready for this as soon
as you plug it in. If the cell asks, do this:

1. Unplug the USB cable.
2. Hold down the small white **BOOTSEL** button on the Pico.
3. Keep holding it while you plug the cable back in, then let go.

**By hand, if that doesn't work:**

1. Download
   [RPI_PICO_W-20260824-v1.29.0.uf2](https://micropython.org/resources/firmware/RPI_PICO_W-20260824-v1.29.0.uf2).
   It is for the Pico W and WH. Other models need
   [their own file](https://micropython.org/download/).
2. Plug in the Pico while holding **BOOTSEL**. A drive called **RPI-RP2** appears.
3. Drag the file onto that drive. The drive disappears by itself: that means it worked. A "disk not
   ejected properly" message is fine.

**What is BOOTSEL?** Short for "boot select". It chooses what the Pico starts: the program installed
on it, or its built-in installer. The installer is a fixed part of the chip, so you can always
start again if an installation goes wrong.

**No internet in the classroom?** Download the file above beforehand and put it in a folder called
`firmware` inside this folder. Don't rename it. Step 0c then uses it instead of downloading. Also start
the notebook once on each laptop while you still have internet, to download the packages.

## Troubleshooting

**Three things that fix most problems:**

1. Press **RUN** on the purple board, or unplug the USB cable and plug it back in. Wait 5 seconds.
2. In the notebook: **Kernel → Restart Kernel**.
3. Run the cells again from the top.

### Messages in the notebook

| Message | What to do |
| --- | --- |
| `NO PICO FOUND` or `No Pico found` | Push the cable in at both ends. Try another cable: some only charge. If the Pico is new, run Step 0c |
| `NOT INSTALLED` | Run Step 0c |
| `CAN'T CHECK` or `could not open it` | Another program is using the Pico. Close Thonny and other notebooks. If you opened this notebook twice, restart the kernel of the other one. On Linux, see [Linux](#linux) |
| `doesn't answer` | Press **RUN** on the purple board or replug the cable, wait 5 seconds, and run the cell again |
| `can't find the light sensor` | Push the sensor cable in firmly at both ends, then run Step 1 again |
| `TOO WEAK` (Step 3) | Point the chip side of the sensor at the RGB light, move it closer, or shade it from the room light |
| `too much light on the sensor` | Shade the sensor from sunlight or a lamp, then run Step 3 again |
| `Lost the Pico` | Plug the cable back in and run Step 1 again |
| `Not connected` | Run Step 1 again |
| `More than one Pico found` | Unplug the others, or choose one: `PicoLab(port="...")` |
| `did not allow writing` (Step 0c) | Your computer asked for permission to use a removable drive. Allow it and run Step 0c again |
| `No module named ...` | Open the notebook with the launcher. See [Open the notebook](#2-open-the-notebook) |

### Things that look wrong

| What you see | Why, and what to do |
| --- | --- |
| No strategy ever finds a match | The sensor moved after the target was measured. Run Step 3, then measure the target again (Step 6a) |
| Bayesian optimization lost | It starts with 5 random colors, so luck plays a part. Run it again |
| The lights next to GP0 and GP1 glow or flicker | Normal: that is the sensor talking |
| It beeps too much | Use the mute switch next to the buzzer |
| "Disk not ejected properly" during Step 0c | Normal: the Pico restarts by itself when it is done |
| The browser didn't open | Copy the `http://localhost:...` address from the launcher's window into your browser |

### Start over completely

Run Step 0c as `install_micropython(reinstall=True)`. It puts MicroPython on the Pico again.
