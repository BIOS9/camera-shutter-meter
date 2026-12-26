# Design

Working assumptions, not final. Parts are being re-selected by parametric
search against [requirements.md](requirements.md).

## Sensor positions

Millimetres from the frame centre, seen as drawn (x along the 36 mm side).

| # | x | y | |
|---|---|---|---|
| 1-4 | +-16 | +-10 | corners: ends of travel, tilt |
| 5 | 0 | 0 | centre, also used alone for leaf shutters |
| 6, 7 | -7.5, +7.5 | -10, +10 | half-frame, outer |
| 8, 9 | +7.5, -7.5 | -5, +5 | half-frame, inner |
| 10, 11 | -12, +12 | -7.5, +7.5 | extra travel points |

Full frame has 7 distinct positions along travel in either direction.
Half frame (18 x 24 mm) uses sensors 5-9.

## Signal chain

photodiode -> transimpedance amplifier -> ADC -> controller -> USB -> PC

Current picks: SFH 2704, 3 x TLV9064, 2 x ADS7953, Teensy 4.1. See [parts.md](parts.md).

Notes on SFH 2704, from its datasheet (v1.6): 1.51 mm^2, 13.4 pF at 0 V,
MSL 3, and the chip is 0.15 mm off the package centre, so aperture holes must
be offset to match.

## Light

Steady (not PWM) LED about 500 mm from the film plane with a narrow lens, red
for timing. Expected signal is about 2 uA per sensor (est.).

## Verified so far

The bench scope measured generator pulses from 125 us to 1 s within 0.04 %, so
it can serve as the reference for this instrument.
