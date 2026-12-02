# Instructor guide

## What students learn

- What makes a lab "self-driving": decide, run, measure, learn, repeat.
- How to turn a measurement into one score.
- Why a strategy that learns usually needs fewer experiments than one that doesn't.
- What *explore* and *exploit* mean, by watching them happen.

Students need no programming experience. They run cells and change a few numbers.

## Before class

**For each board** (about 5 minutes):

- [ ] Connect the sensor and the USB cable ([Hardware setup](hardware_setup.md)).
- [ ] Open the notebook and run Steps 0 to 3. Step 0c installs MicroPython if the board is new.
- [ ] Tape the sensor in place once Step 3 says **GOOD**.
- [ ] Run Step 5. Orange must end with **CORRECT!** and the green flash.
- [ ] Decide about sound: each board beeps on a match. The mute switch is next to the buzzer.

**For the room:**

- [ ] Try one laptop of each kind students will bring. The launchers are tested
  automatically on Windows, Mac and Linux, but **a real board has only been used with a Mac so far.**
- [ ] Ask students to open the notebook once at home: the first start downloads the packages and can
  take a few minutes.
- [ ] No internet in the room? Put the MicroPython file in [`firmware/`](../firmware/README.md) too.
- [ ] Bring a spare USB cable or two, and USB-C adapters.
- [ ] Keep the boards out of direct sunlight.

**The notebook must have no saved results** when you hand it out, because they show the secret color. In
JupyterLab: **Edit → Clear Outputs of All Cells**, then save.

## A class plan (about 60 minutes)

These times are a suggestion. Adjust them after your first class.

| Minutes | Notebook | What happens |
| --- | --- | --- |
| 10 | | Introduce self-driving labs with the loop diagram in [The experiment](experiment.md) |
| 10 | Steps 0 to 3 | Connect, meet the lights, aim the sensor |
| 10 | Steps 4 and 5 | Send colors, then the worked example: blue, red, orange |
| 10 | Step 6 | **Students find the hidden color by hand.** Who needs the fewest guesses? |
| 10 | Steps 7 and 8 | **The computer plays.** Predict the winner before running it |
| 10 | Step 9 | Compare, reveal the secret color, discuss the questions |

**Short on time?** Demonstrate on one board with a projector, and let students call out the guesses in
Step 6.

**Same secret color for everyone:** all notebooks start with the same `TARGET_SEED` in Step 6a. Give each
group its own number if groups shouldn't be able to copy.

## What results to expect

Three runs on one real board, same secret color (196, 65, 35), 20 experiments per strategy. The goal
is an error of 0.01 or less.

| Best error | Run 1 | Run 2 | Run 3 |
| --- | --- | --- | --- |
| Random search | 0.0149 | 0.0159 | 0.0218 |
| Grid search | 0.0151 | 0.0165 | 0.0209 |
| **Bayesian optimization** | **0.0056** | **0.0044** | **0.0029** (30 experiments) |

- Only Bayesian optimization reached the goal in these runs. That is the typical picture, not a
  guarantee: it starts with random colors, so it can be unlucky, and random search can be lucky.
- Grid search tries the same colors every time, so its result depends on whether the secret
  happens to be near one of its points.
- Following the hints, a player found six different secrets in 1 to 6 guesses. The hints are strong. For
  a fair contest with the computer, use `hints=False`.
- Sending the same orange again gave an error of about 0.001, so a score of 0.01 is well above the
  measurement noise when the sensor is aimed.

## Notes on the student questions

The questions are in [The experiment](experiment.md#questions-for-students).

1. **Why divide by the total?** So that only the mix counts. Without it, the right color at the wrong
   brightness would score badly, and there would be one correct brightness to find too.
2. **Guesses by hand.** Students usually describe the loop themselves: keep what helped, undo what
   didn't, take smaller steps. That is exploiting.
3. **Is the order the same?** Not always: random choices differ between runs. One run is not enough
   to say which strategy is better.
4. **Explore and exploit.** Dots near the best color are exploiting. A dot with a very different color and a
   high error, late in the run, is exploring.
5. **Different numbers, both correct.** (234, 74, 46) and (196, 65, 35) have nearly the same mix of red,
   green and blue. Only the brightness differs, and the score ignores it.
6. **One day per experiment.** Every experiment saved is a day saved, so a strategy that learns is worth
   its extra computing time.

## If a board fails in class

Press **RUN** on the purple board, restart the kernel, and run from the top. If that doesn't help, use
[Troubleshooting](troubleshooting.md). Reinstalling MicroPython takes about a minute, and the board
can't be broken by a failed installation.
