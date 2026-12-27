# Budget version

A cheaper design that keeps all 11 sensors and records full waveforms. It
changes the ADC, controller and op-amp of the main design ([design.md](design.md)).
Nothing here has been built or tested. Prices are from 2026-12-27.

## Design

    11 x SFH 2704 -> 3 x MCP6489 -> 2 x BD79104 -> Pico 2 -> USB

- Sensors 1-6 go to one ADC and 7-11 to the other. The second ADC has one free
  slot in its scan, used by the flash or sensor port. Five inputs are spare in all.
- 5 GPIO: shared chip select, clock and channel select, and one data line from
  each ADC, so both chips convert at the same time.
- Up to 1 MS/s per chip, or about 167 kS/s per sensor with 6 inputs scanned.
- Inputs on one chip are read 1 us apart, 5 us from first to last. The offset is
  fixed, so software corrects it.
- Raw data at full rate is about 4 MB/s (two 16-bit words per us), so about
  450 kB of the Pico 2's 520 kB RAM holds 110 ms. See Capture for longer exposures.
- Sensors 1-5 can be fitted first and the other six added later.

## Capture

The ADCs run continuously into a ring buffer, and results go to the PC after the
shot. USB is full speed only, about 1 MB/s at best, so full-rate raw data cannot
be streamed. There are two modes:

- **Events** (default, any speed): described below.
- **Raw** (debugging, 1/15 s and faster): saves everything. Packing samples to
  12 bits would extend it to about 160 ms, enough for 1/8 s. Use it to tune the
  trigger level and to check that event mode misses nothing.

### Event mode

The firmware saves events, not whole exposures, so memory use depends on how much happens and not on how long
the shutter is open.

- An event starts when any sensor moves more than about 5 % of full signal from
  its last settled level. Comparing with the settled level, not the previous
  sample, also catches slow changes such as a leaf shutter opening.
- It includes 1 ms from before the trigger and ends once all sensors have been
  quiet for 2 ms. A change during that time extends the same event.
- Each event stores its start time as a sample count, the settled level of every
  sensor before and after, and the raw samples of all 11 sensors.
- There is no fixed number of events per shot: bounce or a curtain reopening is
  another event, or part of the same one.
- An average per sensor every 10 ms (about 2 kB/s) shows drift between events.
- Events have a maximum length, so a flickering light cannot fill the RAM. An
  event cut short, or lost because RAM is full, must be flagged.
- The PC finds the 50 % points from the raw samples, so the trigger level does
  not affect accuracy.

Raw samples take about 3.7 kB per ms. Estimated use per shot is 45 kB for a
vertical shutter at 7.3 m/s and 95 kB for a horizontal one with 10 ms of travel. The thresholds and
times above are starting values to tune on real shutters.

## Host and portable use

The device always works with a host, a PC or an Android phone, and has no screen
of its own. The Android and light figures below are estimates or from memory and
have not been tested.

- **Power:** from the host over USB, roughly 50-100 mA. USB 5 V feeds the Pico 2
  and, separately, the clean 3.3 V regulator for the op-amps and ADCs.
- **Connector:** the Pico 2 has micro-USB. The PCB should have a USB-C socket,
  with two 5.1 kohm resistors, wired to the Pico's USB test pads.
- **App:** a web page using WebUSB in Chrome, so one app serves Android and PC.
  A native Android app is the fallback. iPhones are not supported.
- **Light:** any steady, small and bright light in front of the lens mount. The
  gain is designed for the LED in [design.md](design.md), not for a phone. A
  phone torch may also work (0.3-1 uA expected at 50-100 mm) but nothing depends
  on it. A phone screen is too dim, and its large area blurs the curtain edges.
- **Holding it:** an elastic strap or clip around the camera, with foam to keep
  room light out. The board rests on the film rails and must not touch the curtains.

### Automatic capture

No button is needed, because a closed shutter is dark.

1. Wait until all sensors have been dark for 0.5 s, then report ready.
2. Record events from the first light until it has been dark for 0.3 s. Bounce
   is therefore part of the same shot.
3. Send the shot to the host and go back to step 1.

- If it never gets dark, report that the board is not sealed against the camera.
- Report weak or uneven light, and any sensor that never lights.
- Brightness and flicker can only be checked while the shutter is open, so a
  session starts with one slow shot (B or 1 s).
- A status LED on the side facing away from the sensors shows ready, captured
  and problem. A button footprint is optional.

## Ports

Each port has its own spare input on the second ADC. The firmware scans the one
in use. Scanning both lowers the rate from 167 to about 143 kS/s per sensor.

- **Flash sync (2 pins):** the camera's contact pulls down a 1 kohm pull-up.
  A 10 kohm series resistor, clamp diodes and a small capacitor protect the ADC.
  It is read as a voltage because electronic cameras may not pull it to 0 V, and
  polarity matters for them. Test without a flash fitted: old flashes can put
  over 200 V on the contact, and the clamps are only for accidents.
- **Sensor (3 pins: 3.3 V, 0-3.3 V signal, ground):** for any sensor with a
  voltage output. To see the flash itself, including built-in flashes, use an
  SFH 2704 from 3.3 V to the signal with a resistor to ground (start at 1 kohm).
  A flash is bright enough to need no amplifier. The resistor goes on the
  sensor's lead, so the port stays general. The same circuit placed near the
  light source can watch for flicker. An OPT101 suits dim light but is slower.

For a flash built into the camera, the sensor sits in a black cap over the
flash, which also keeps flash light out of the lens. Both ports can start a
recording, so that a pre-flash or a flash with the shutter closed is not missed,
and a shot can contain several flashes. Not checked: whether such cameras fire
normally with the back open and no film.

With the flash port the app can report whether X-sync falls between the first
curtain opening fully and the second one starting, the M and FP delays, and
contact bounce.

## Aperture plate

A second PCB, not a 3D print: FDM cannot make reliable 0.4 mm holes, and thin
plastic lets light through. Printed parts are fine for the housing and spacer.

- 0.8 mm thick or less, so that light at an angle still gets through at the corners.
- Solid copper on both sides and black solder mask, to block light.
- Plated 0.4 mm holes, offset 0.15 mm to match the SFH 2704 chip.
- Hole position matters more than size: 0.1 mm is 0.5 % of a 20 mm travel.
- Alternative: cut the holes in the steel solder paste stencil, painted black.

JLCPCB's hole limits, tolerances and price for this board are not checked yet.

## Resolution needed

About 6 effective bits, not the 10 in [requirements.md](requirements.md).
The fastest curtain edge takes about 55 us to cross an aperture, so one 6-bit step is 0.9 us, or 0.7 % of
1/8000. The chosen 12-bit ADC leaves room for a weaker signal than expected.

## Parts and cost

All chips come from Mouser and the bare boards from JLCPCB. Every further
supplier adds its own shipping, so parts that need one were ruled out.

| Part | Unit | 1 board, NZ$ | 2 boards, NZ$ |
|---|---|---|---|
| SFH 2704, with one spare (12 / 23) | NZ$1.21 | 14.52 | 27.83 |
| MCP6489T-E/ST, 3 per board | NZ$0.902 | 2.71 | 5.41 |
| BD79104FV-LAE2, 2 per board | NZ$8.31 | 16.62 | 33.24 |
| Raspberry Pi Pico 2 (SC1631, no headers) | NZ$9.40 | 9.40 | 18.80 |
| PCB, 2-layer, up to 100 x 100 mm, 5 pieces | US$2 | 3.71 | 3.71 |
| Regulator, resistors, capacitors (guess) | US$2 | 3.71 | 7.43 |
| **Total** | | **50.67** | **96.42** |

At 1 USD = 1.8565 NZD. Shipping, GST, the light, the aperture plate, solder
paste, USB-C socket, status LED and strap are not included.

## Op-amp: MCP6489 (decided)

Datasheet (DS20006679) check: 10 MHz, 1.8-5.5 V, inputs to 0.3 V beyond both
rails, output within about 10 mV of the rails (10 kohm load), unity-gain stable,
offset 1.6 mV at most, 1 pA typical bias current, 6 pF common-mode input
capacitance. It costs NZ$0.90 at
Mouser against NZ$2.76 or more for TLV9064. MCP6489-E/SL is the same part in
SOIC-14, at the same price, with 322 in stock.

Search limits for alternatives: quad, 3.3 V single supply, bias current under
100 pA, gain bandwidth 5 MHz or more, rail-to-rail output, input range including
0.25 V, unity-gain stable. Offset up to about 5 mV is fine, because the dark
level is subtracted.

Rejected after reading their datasheets:

- MC33079: needs +-5 V at least (10 V in total; distributors list this as
  "5-18 V"), and its 300 nA bias current is an error of 0.14 V across 470 kohm.
- TL084H: needs 4.5 V, and its inputs only work from 1.5 V above the negative
  rail. On 5 V its output could also exceed the ADC's 3.3 V limit.

With 470 kohm and about 2.2 pF of feedback, the calculated bandwidth is about
150 kHz (2.3 us rise). Three quads give 12 amplifiers: 11 for the sensors and
one as the bias buffer.

## ADC: BD79104FV-LAE2 (decided)

Datasheet (TSZ02201-05H5AFH22020-1-2) check: 8 inputs, 12 bit, 0.5-1 MS/s,
10-20 MHz clock, 2.7-5.25 V analog and 1.65 V to VDD logic supply, 11.6
effective bits at 3 V, 28 pF input while tracking. SSOP-B16, 2169 in stock.

- The pinout matches TI's ADC128S102, a possible second source. Compare the
  package drawings during layout.
- The supply is the reference, so it needs its own clean 3.3 V regulator.
- Acquisition lasts 3 clocks (150-300 ns), so each op-amp should drive its input
  through a small resistor and capacitor. Values are to be tested.

Alternatives, for two boards:

| Option | ADC cost, NZ$ | Rate per sensor | Why not |
|---|---|---|---|
| 4 x ADC128S102 | 23.58 | ~167 kS/s | LCSC; NZ$16.83 or more each at Mouser |
| 2 x TPC5120S16-TS7R-S | 18.24 | 91 kS/s | DigiKey; only just meets the minimum; datasheet not read |
| 22 x ADC121S101CIMF (TOKMAS), 3 spares | 19.49 | 200 kS/s | LCSC; clone, untested |
| 6 x ADC084S051CIMM/NOPB | 40.86 | 125 kS/s | 8 bit and dearer |
| 12 x ADC1283IPT | 40.44 | 100 kS/s | 200 kS/s per chip, so 6 chips per board |

## Controller: Raspberry Pi Pico 2 (decided)

- PIO clocks both ADCs and reads them without CPU work.
- Twice the RAM of the original Pico for NZ$1.88 more, with the same pinout.
- Early RP2350 chips have a fault with internal pull-downs, so do not use them.
- Do not power the ADCs or op-amps from its 3.3 V pin: that supply is noisy and
  would be the ADC reference.
- A bare STM32H523RCT7 (NZ$11.45) could replace the Pico and both ADCs and save
  about NZ$19 over two boards. Rejected because it is hard to breadboard and a
  wiring mistake could leave a dead board.

## Assembly

- SFH 2704 has 1.9 x 0.4 mm pads: use paste with hot air or a hotplate. It is
  MSL 3, so bake it first if the bag has been open for more than a week.
- TSSOP-14 and SSOP-B16 are fine to hand solder under a microscope.

## Alternatives considered

| Idea | Result |
|---|---|
| Pico's own ADC | 500 kS/s in total and 3 usable inputs. Five OPT101 fit if two pairs share a pin through 10k and 20k resistors |
| Shared ramp and one comparator per sensor | Works ([Fermilab](https://lss.fnal.gov/archive/2011/conf/fermilab-conf-11-586-e.pdf) built 16 channels), but the Pico has no comparators |
| Comparator with a threshold at 50 % of peak | Gives timing only, no waveform |
| STM32G474 board | Five ADCs and internal op-amps; the simplest choice for 5 sensors. Pin access not checked |
| OPT101 | Built-in amplifier, no op-amp needed; about 28 us rise and NZ$19 each at 5 |
| BPW34 | No more signal than SFH 2704 behind a 0.4 mm aperture, and more capacitance |
| Photodiode and 100 kohm straight into a 12-bit ADC | Saves the op-amps, but gives about 0.2 V. Worth one breadboard test |
| Four-channel scope | Real waveforms from 4 sensors with no firmware; good for first tests |

## Before ordering boards

1. Measure the signal from one SFH 2704 behind a 0.4 mm hole. The 2 uA figure is
   an estimate, and the gain depends on it.
2. Test one BD79104 with an MCP6489 driving it and the Pico 2 reading it at full
   rate, and choose the resistor and capacitor at the ADC input.
3. Get shipping quotes from Mouser and JLCPCB.
