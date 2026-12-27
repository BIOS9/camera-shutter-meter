# Spec Delta

## Purpose

Converts the light on one photodiode to digital samples that a controller reads, with a signal that rises in proportion to the light.

## ADDED Requirements

### Requirement: AFE-001 Gain and range
The amplifier output SHALL be 0.25 V +-0.05 V in the dark and SHALL rise by 0.47 V +-2 % per microampere of photodiode current, up to 6 uA.

#### Scenario: Dark
- **WHEN** the photodiode current is 0 uA
- **THEN** the output is between 0.20 V and 0.30 V

#### Scenario: Brightest specified light
- **WHEN** the photodiode current is 6 uA
- **THEN** the output is 2.82 V +-2 % above its dark level

### Requirement: AFE-002 Speed
The amplifier output SHALL rise from 10 % to 90 % within 5 us after a step in photodiode current. This is less than a tenth of the 55 us that a curtain edge at 7.3 m/s takes to cross a 0.4 mm aperture.

#### Scenario: Step in light
- **WHEN** the photodiode current steps from 0 uA to 2 uA
- **THEN** the output rises from 10 % to 90 % of its change within 5 us

### Requirement: AFE-003 Stability
The amplifier output SHALL overshoot a step by less than 5 % for any amplifier gain bandwidth from 5 MHz to 20 MHz and any total input capacitance from 15 pF to 40 pF.

#### Scenario: Extremes of the parts
- **WHEN** the photodiode current steps from 0 uA to 2 uA at each combination of the lowest and highest gain bandwidth and input capacitance
- **THEN** the overshoot is less than 5 %

### Requirement: ADC-001 Settling
The voltage at the ADC input SHALL be within 3.2 mV, one part in 1024 of 3.3 V, of its final value when the ADC stops sampling, at a clock of 20 MHz.

#### Scenario: Switch from a grounded input
- **WHEN** the ADC switches from a grounded input to an amplifier output of 3.07 V
- **THEN** the voltage on its sampling capacitor is within 3.2 mV of the amplifier output after 150 ns

### Requirement: PWR-001 Separate supply
The amplifier and both supply pins of the ADC SHALL be powered by a 3.3 V regulator on the board, fed from the 5 V pin of the controller connector.

#### Scenario: Supply connections
- **WHEN** the netlist is exported from the schematic
- **THEN** the amplifier and both ADC supply pins are on the regulator's output, and the controller's 3.3 V is not connected to the board

### Requirement: SCH-001 Electrical rules
The schematic SHALL have no errors or warnings in KiCad's electrical rule check, and no exclusions.

#### Scenario: Faulty schematic
- **WHEN** the check runs on a schematic with an unconnected input pin
- **THEN** the check fails and names the pin
