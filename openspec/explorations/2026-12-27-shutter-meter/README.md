# Shutter meter: research

Source material for the first hardware changes, written 2026-12-26 and
2026-12-27. It records what was known then. The specs in `openspec/specs/`
take precedence over it.

| File | Content |
|---|---|
| [requirements.md](requirements.md) | cameras, derived limits, part search criteria |
| [design.md](design.md) | sensor positions and light, and a Teensy 4.1 / ADS7953 signal chain |
| [budget.md](budget.md) | Pico 2 / BD79104 / MCP6489 design, capture method, ports, costs |
| [parts.md](parts.md) | part search results for the Teensy design |

## Decision, 2026-12-27: Pico 2, BD79104 and MCP6489

The signal chain in budget.md is the baseline: 11 x SFH 2704, 3 x MCP6489,
2 x BD79104, Pico 2. It costs less, and the datasheets of its op-amp and ADC have been read
against the requirements.

The Teensy 4.1 / ADS7953 / TLV9064 chain in design.md and parts.md is the
rejected alternative. The sensor positions, light and photodiode choice in
those files apply to both.

Where the files disagree on resolution, budget.md applies: about 6 effective
bits are needed, not 10.
