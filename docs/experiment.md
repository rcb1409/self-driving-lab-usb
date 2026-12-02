# The experiment

## What is a self-driving lab?

In a normal lab, a person decides what to try next. In a **self-driving lab**, a computer does: it
runs an experiment, looks at the result, and uses it to choose the next one. The point is to
find a good answer with **as few experiments as possible**, because real experiments cost time and
material.

![One turn of the self-driving loop](images/closed_loop.svg)

Baird and Sparks asked what the smallest complete example of such a lab would be. Their answer uses
light instead of chemistry: it is cheap, fast and safe, but it has the same parts as a real one.

| In a materials lab | Here |
| --- | --- |
| The recipe: amounts, temperature, time | Three numbers from 0 to 255: R, G, B |
| The machine that makes the sample | The RGB light |
| The instrument that measures it | The AS7341 light sensor |
| The property you want | The light pattern of the hidden target |
| The scientist who plans the next experiment | You, or the computer |

## What is measured

The sensor counts light in 8 color bands:

| Band (nm) | 410 | 440 | 470 | 510 | 550 | 583 | 620 | 670 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Looks | violet | blue-violet | blue | green | yellow-green | yellow-orange | orange-red | deep red |

These 8 numbers together are called a **spectrum**. Our red light shows up mostly at 620 nm, green at
510 nm, and blue at 440 to 470 nm.

Every measurement is done twice: once with the light off, once with it on. The difference is our light
alone, without the room light.

## How a guess is scored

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

## How the computer chooses

| Strategy | How it picks the next color | Learns from results? |
| --- | --- | --- |
| **Random search** | Any color | No |
| **Grid search** | Evenly spaced colors, in a fixed order | No |
| **Bayesian optimization** | The color that promises the biggest improvement | **Yes** |

**Bayesian optimization**, step by step:

1. Try 5 random colors to get some data.
2. Fit a model (a *Gaussian process*) to all results so far. For every possible color, it predicts the
   error **and how unsure that prediction is**.
3. Pick the color with the highest **expected improvement**. That is either a color that looks good
   (*exploit*) or one the model knows little about (*explore*).
4. Run it, add the result, and go back to 2.

This is why it sometimes tries a strange color late in a run: it is exploring.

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

## Questions for students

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

## Reference

S. G. Baird and T. D. Sparks, "What is a minimal working example for a self-driving laboratory?",
*Matter* 5(12), 4170-4178 (2022).
[doi.org/10.1016/j.matt.2022.11.007](https://doi.org/10.1016/j.matt.2022.11.007)

Build instructions for the authors' Wi-Fi version: S. G. Baird and T. D. Sparks, "Building a 'Hello
World' for self-driving labs: The Closed-loop Spectroscopy Lab Light-mixing demo",
[PMC10244891](https://pmc.ncbi.nlm.nih.gov/articles/PMC10244891/), and their code at
[sparks-baird/self-driving-lab-demo](https://github.com/sparks-baird/self-driving-lab-demo).
