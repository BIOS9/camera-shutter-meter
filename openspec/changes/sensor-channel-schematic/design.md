# Design

## Context

Requirements and part choices come from the research in
`openspec/explorations/2026-12-27-shutter-meter/`. Values marked (est.) are not measured.

## Goals / Non-Goals

- Goal: show by simulation that the amplifier is fast and stable enough, and that
  it can drive the ADC.
- Goal: a circuit that can be copied for each of the 11 sensors.
- Non-goal: proving the real light level. That needs a measurement.

## Decisions

### KiCad holds the schematic
Its files are text, it runs from the flake without a window, and it checks
schematics from the command line. Schematics written as code (SKiDL, atopile)
were rejected, because a person reviews this circuit as a drawing.

### Amplifier: MCP6489, 470 kohm and 2.2 pF
Datasheet DS20006679: 10 MHz gain bandwidth, 6 pF common-mode input capacitance.

- **Direction:** the photodiode's cathode is on the inverting input and its anode
  on ground. The non-inverting input is held at 0.25 V, so the output rises with
  light and never has to reach 0 V.
- **Range:** 2 uA (est.) gives 0.25 V + 0.94 V = 1.19 V. 6 uA gives 3.07 V, which
  leaves three times the expected signal before clipping at 3.3 V.
- **Speed:** 1 / (2 pi x 470 kohm x 2.2 pF) = 154 kHz, or a 10-90 % rise of about
  2.3 us. The fastest edge to measure lasts about 55 us: a 0.4 mm aperture
  crossed at 7.3 m/s.
- **Stability:** with 13.4 pF from the SFH 2704 (datasheet v1.6), 6 pF from the
  amplifier and 2 pF of wiring (est.), the usual minimum for the feedback
  capacitor is about 0.9 pF at 10 MHz and 1.2 pF at 5 MHz. 2.2 pF is above both.

One of the four amplifiers buffers the 0.25 V level. The other two are connected
as followers of that level, so that no input floats.

### ADC: BD79104, all power from one regulator
Datasheet TSZ02201-05H5AFH22020-1-2: the supply is also the reference, and the
logic supply must not exceed the analogue supply. Both therefore come from the
board's own 3.3 V regulator. The Pico 2's 3.3 V pin was rejected as a source: it
is noisy, and could be higher than the analogue supply.

### ADC inputs
A small resistor and capacitor sit between amplifier and ADC, because the ADC
draws charge for 28 pF within 150 ns at a 20 MHz clock. The simulation chooses
their values. A second input measures the 0.25 V level and a third is grounded,
which allows a check of how much one input disturbs the next. The rest are grounded.

### Simulation model
The amplifier is modelled from datasheet figures: gain bandwidth, output
resistance and output range. The manufacturer's model was rejected until its
licence is known to allow a copy in this repository. The model leaves out noise
and temperature.

## Risks / Trade-offs

- [The simulation is only as good as the model] → run it over a range of gain
  bandwidth and capacitance, and list what only a measurement can show.
- [The 2 uA estimate may be wrong] → the gain is set by one resistor.
- [An AI may draw a correct circuit that is hard to read] → a person approves the
  drawing, and task 1.1 tries the drawing method on a small part first.

## Open Questions

- Which regulator? Task 1.2 proposes one with its datasheet; a person approves it.
