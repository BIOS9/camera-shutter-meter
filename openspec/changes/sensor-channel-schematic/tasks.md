# Tasks

## 1. Settle the unknowns

- [ ] 1.1 Draw only the amplifier in KiCad format; a person confirms from the exported drawing that it reads well
- [ ] 1.2 Propose a 3.3 V regulator from its datasheet; a person approves it, and design.md records it

## 2. Checks first

- [ ] 2.1 Add a flake check that runs KiCad's electrical rule check; it fails on a schematic with an unconnected input
- [ ] 2.2 Write the simulation and netlist tests for AFE-001 to AFE-003, ADC-001 and PWR-001; each fails on a circuit with one wrong value or connection

## 3. Schematic

- [ ] 3.1 Store the symbols in `hardware/sensor-channel/`, with source and licence, and compare each pin with its datasheet
- [ ] 3.2 Complete the schematic; the checks from 2.1 and 2.2 pass
- [ ] 3.3 A person approves the schematic

## 4. Documentation

- [ ] 4.1 Describe the circuit in `docs/sensor-channel.md`, including what only a measurement can show; all links resolve
- [ ] 4.2 Link the requirements in `verification/coverage.toml`; `speccheck check` passes after comparison
