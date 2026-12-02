# Software setup

You need this folder on your laptop. On the GitHub page, click **Code**, then **Download ZIP**, and
unzip it. (With git: clone the repository.)

## Open the notebook

The launcher installs [uv](https://docs.astral.sh/uv/), a small tool that gets Python and the packages,
and then opens the notebook in your browser. The first start needs internet and takes a few
minutes. **Keep the launcher's window open** while you work; closing it stops the notebook.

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

## Set up the Pico (once per board)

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

Next: open the notebook and run it from the top. To understand what you see, read
[The experiment](experiment.md).
