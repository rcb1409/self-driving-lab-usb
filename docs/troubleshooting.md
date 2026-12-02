# Troubleshooting

**Three things that fix most problems:**

1. Press **RUN** on the purple board, or unplug the USB cable and plug it back in. Wait 5 seconds.
2. In the notebook: **Kernel → Restart Kernel**.
3. Run the cells again from the top.

## Messages in the notebook

| Message | What to do |
| --- | --- |
| `NO PICO FOUND` or `No Pico found` | Push the cable in at both ends. Try another cable: some only charge. If the Pico is new, run Step 0c |
| `NOT INSTALLED` | Run Step 0c |
| `CAN'T CHECK` or `could not open it` | Another program is using the Pico. Close Thonny and other notebooks. If you opened this notebook twice, restart the kernel of the other one. On Linux, see [Software setup](software_setup.md#linux) |
| `doesn't answer` | Press **RUN** on the purple board or replug the cable, wait 5 seconds, and run the cell again |
| `can't find the light sensor` | Push the sensor cable in firmly at both ends, then run Step 1 again |
| `TOO WEAK` (Step 3) | Point the chip side of the sensor at the RGB light, move it closer, or shade it from the room light |
| `too much light on the sensor` | Shade the sensor from sunlight or a lamp, then run Step 3 again |
| `Lost the Pico` | Plug the cable back in and run Step 1 again |
| `Not connected` | Run Step 1 again |
| `More than one Pico found` | Unplug the others, or choose one: `PicoLab(port="...")` |
| `did not allow writing` (Step 0c) | Your computer asked for permission to use a removable drive. Allow it and run Step 0c again |
| `No module named ...` | Open the notebook with the launcher. See [Software setup](software_setup.md) |

## Things that look wrong

| What you see | Why, and what to do |
| --- | --- |
| No strategy ever finds a match | The sensor moved after the target was measured. Run Step 3, then measure the target again (Step 6a) |
| Bayesian optimization lost | It starts with 5 random colors, so luck plays a part. Run it again |
| The lights next to GP0 and GP1 glow or flicker | Normal: that is the sensor talking |
| It beeps too much | Use the mute switch next to the buzzer |
| "Disk not ejected properly" during Step 0c | Normal: the Pico restarts by itself when it is done |
| The browser didn't open | Copy the `http://localhost:...` address from the launcher's window into your browser |

## Start over completely

Run Step 0c as `install_micropython(reinstall=True)`. It puts MicroPython on the Pico again.
