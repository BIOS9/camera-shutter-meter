# How it works

## What is measured

A focal plane shutter has two curtains. The first uncovers the film and the
second covers it again. At high speeds the second starts before the first has
finished, so a moving slit crosses the frame.

A sensor behind a small hole sees light from the moment the first curtain passes
until the second one arrives. That time is the exposure at that point. Comparing
several points shows how fast each curtain moves and whether the exposure is even.

A leaf shutter opens and closes from the middle, so one sensor in the centre is enough.

## Why the light level is recorded

A curtain edge takes time to cross the hole, so the light rises and falls
gradually. The exposure is measured between the moments when the light passes
half of that sensor's own peak. Finding those moments needs the whole curve, not
only an on/off signal.

## Signal path

    light -> photodiode -> amplifier -> analogue-to-digital converter -> controller -> USB -> computer

The [research notes](../openspec/explorations/2026-12-27-shutter-meter/README.md)
give the sensor positions, chosen parts and calculations.
