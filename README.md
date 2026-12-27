# Camera shutter meter

An instrument for people who repair film cameras. It measures what a shutter
really does: exposure time at several points in the frame, curtain travel,
evenness, bounce and flash sync.

Eleven light sensors sit where the film would be, and a steady light shines
through the open lens mount. Each sensor's light level is recorded while the
shutter fires, and a computer works out the timing from the recordings.

**There is no board, firmware or app in this repository, so it cannot be built
or used as an instrument.** It contains the research behind the design and the
tools that check the work.

## Made with AI

AI (Anthropic's Claude) writes most of this repository, including the research,
specs, code and documentation, under a person's direction. AI makes convincing
mistakes, and the automated checks cannot catch all of them. Check part numbers,
calculations and circuits against the datasheets before you spend money, build
anything or connect it to a camera. The licences provide no warranty.

## Find your way

- [How it works](docs/how-it-works.md): the measurement, explained
- [Searching for parts](docs/part-search.md): using the part search tools
- [Running an AI agent](docs/agent-sandbox.md): the sandbox agents work in
- [Contributing](CONTRIBUTING.md): set up, make a change, run the checks
- [Research](openspec/explorations/2026-12-27-shutter-meter/README.md): parts, costs and design choices

## Licence

Code is under AGPL-3.0-or-later, the hardware design, including its research notes,
under CERN-OHL-S-2.0 and other documentation under CC-BY-SA-4.0. If you distribute a modified version, share it under the same terms.
The texts are in [LICENSES](LICENSES).
