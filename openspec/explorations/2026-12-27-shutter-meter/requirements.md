# Requirements

Values marked (est.) are estimates that have not been measured or checked
against a manual.

## Cameras

| Camera | Shutter | Top speed (est.) | Curtain speed (est.) |
|---|---|---|---|
| Nikon F4 | vertical focal plane | 1/8000 | 7.3 m/s |
| Canon EOS 500 | vertical focal plane | 1/2000 | not estimated |
| Canon New F-1 | horizontal focal plane | 1/2000 | 3.6 m/s |
| Canon Demi EE17 | leaf, half frame | 1/500 | n/a |
| Olympus mju II Zoom 80 | leaf, automatic | n/a | n/a |

The F4 is the worst case. Half-frame focal plane shutters should also work.

## Derived

- Aperture over each sensor: 0.4 mm. The F4's slit at 1/8000 is about 0.9 mm
  (est.), and the aperture must stay well below that.
- An F4 curtain edge takes about 55 us (est.) to cross the aperture. This, not
  the electronics, limits edge sharpness.
- Exposure time is measured between the 50 % points of each sensor's own peak,
  so the signal must be digitised. A fixed comparator threshold is not enough.

## Photodiode

| | Must | Prefer |
|---|---|---|
| Type | photodiode, not phototransistor | PIN |
| Response | useful at 620-660 nm, no daylight filter | also usable with white light |
| Active area | larger than the 0.4 mm aperture plus 0.3 mm misalignment each way (1.0 mm across) | 1-2 mm^2 |
| Body | 4 mm across or less | under 1 mm tall, surface mount |
| Speed | under 2 us | |
| Capacitance | under 80 pF | under 20 pF |

## Op-amp (transimpedance, 470 kohm)

| | Must | Prefer |
|---|---|---|
| Supply | works at 3.3 V single supply | |
| Input bias current | under 100 pA | under 10 pA |
| Gain bandwidth | 5 MHz | 10 MHz or more |
| Inputs / outputs | input range includes 0.25 V, rail-to-rail output | rail-to-rail both |
| Channels | 12 in total (11 sensors and a bias buffer) | quad |
| Package | hand solderable with an iron or hot air | SOIC or TSSOP |

## ADC

| | Must | Prefer |
|---|---|---|
| Inputs | 11 or more in total | simultaneous sampling |
| Resolution | 10 effective bits | 12 bit or more |
| Rate per input | 91 kS/s (5 samples per F4 edge) | 180 kS/s or more (10 per edge) |
| Rate, all 11 inputs | 1 MS/s | 2 MS/s or more |
| Supply | 3.3 V, or 5 V analog with 3.3 V logic | 3.3 V only |
| Interface | reachable by the controller at full rate | SPI |
| Package | hand solderable with hot air | leaded |

## Controller

| | Must | Prefer |
|---|---|---|
| ADC link | sustain the chosen ADC's rate by DMA | |
| PC link | about 4 MB/s sustained, or RAM for a whole fast shot (about 20 ms, 80 kB) | USB high speed |
| Form | available as a ready-made board | |

## Suppliers

Mouser, DigiKey, element14, JLCPCB/LCSC.
