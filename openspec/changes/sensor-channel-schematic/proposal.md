# Sensor channel schematic

## Why

The 11-sensor design rests on calculations. A schematic of one channel, with its
simulation, tests them before a full board repeats any mistake eleven times.

## What Changes

- Adds a KiCad schematic of one light sensor channel: photodiode, amplifier,
  analogue-to-digital converter (ADC), power supply and a connector for a
  Raspberry Pi Pico 2.
- A flake check runs KiCad's electrical rule check on it.
- A test simulates the circuit exported from the schematic, so the simulated
  values cannot differ from the drawn ones.

## Capabilities

### New Capabilities
- `sensor-channel`: converts the light on one sensor to digital samples

### Modified Capabilities

None.

## Impact

- Adds `hardware/sensor-channel/` with its symbols, a flake check, a test and a
  page in `docs/`.
- Checks need KiCad and ngspice, which makes the first run on GitHub slower.
- Out of scope: board layout, fabrication files, firmware and the aperture plate.
  Nothing is ordered or built.
