# Hardware setup

About 5 minutes. No soldering and no tools.

## The parts

![The kit: sensor on the left, board with the Pico in the middle, USB cable and adapter](images/kit_photo.jpg)

| Part | What it does |
| --- | --- |
| **Raspberry Pi Pico WH** (green) | The small computer. "WH" means it comes with the pins already attached |
| **Cytron Maker Pi Pico** (purple) | Holds the Pico. Has the RGB light, the small lights, the buzzer and the Grove ports |
| **AS7341 light sensor** (small, black) | Measures light in 8 colors, from violet to deep red |
| **Sensor cable** (4 thin wires) | STEMMA QT plug at the sensor, Grove plug at the purple board |
| **USB cable** (USB-A to micro-USB) | Power and messages between laptop and Pico |
| **USB-C adapter** | Only if your laptop has no USB-A port |
| **Tape, and a box or stand** | Holds the sensor above the light. The purple box the board comes in works |

The paper puts the cost at under 100 US dollars and has a
[parts list](http://www.adafruit.com/wishlists/553992).

## Where everything is

![The board from above, with labels](images/board_map.svg)

## Connect it

1. **Put the Pico into the purple board**, if it isn't already. The Pico's USB socket points to the
   edge of the board next to the RGB light. Press evenly until it sits flat.
2. **Connect the sensor.** The small plug goes into the sensor, the larger one into any **Grove**
   port on the purple board. Each plug fits only one way round: don't force it.
3. **Connect the USB cable** to the Pico, then to your laptop. Use a cable that carries data: some
   only charge.

## Place the sensor

![The whole setup, seen from the side](images/setup_side_view.svg)

- Put the sensor about **3 inches (8 cm)** above the RGB light, the white square marked **RGB**.
- The **chip side** of the sensor, the side with the parts on it, faces the light.
- **Tape it so that it can't move.** If it moves after you measured the target, the scores are no
  longer correct.
- Don't let the back of the sensor touch metal parts of the purple board.
- The light is bright. Don't stare into it.

You don't have to get it perfect by eye. **Step 3** of the notebook helps: the row of small lights
climbs as you aim better, and the notebook says **GOOD** when it is right.

Next: [Software setup](software_setup.md)
