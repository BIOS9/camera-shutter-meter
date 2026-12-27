# board-rule-checks Specification

## Purpose

Applies KiCad's design and electrical rule checks to every board and schematic so that rule violations are found without opening the KiCad editor.

## Requirements

### Requirement: BOARD-001 Violations fail
The board check SHALL fail and name the violation type when KiCad reports any violation, unconnected item or difference between schematic and board.

#### Scenario: Tracks of two nets cross
- **WHEN** a board has crossing tracks that belong to different nets
- **THEN** the check fails and reports `tracks_crossing`

#### Scenario: Net is not fully routed
- **WHEN** two pads of one net have no connection
- **THEN** the check fails and reports `unconnected_items`

#### Scenario: Schematic breaks an electrical rule
- **WHEN** a schematic has a label that is connected to nothing
- **THEN** the check fails and reports `label_dangling`

#### Scenario: Board and schematic differ
- **WHEN** a board has a footprint that its schematic does not contain
- **THEN** the check fails and reports `extra_footprint`

#### Scenario: Board has no violations
- **WHEN** every net is routed and no rule is broken
- **THEN** the check passes

### Requirement: BOARD-002 Unreadable files fail
The board check SHALL fail when KiCad cannot read a file, instead of treating it as free of violations.

#### Scenario: File is not a board
- **WHEN** a `.kicad_pcb` file does not contain a board
- **THEN** the check stops with an error that names the file
