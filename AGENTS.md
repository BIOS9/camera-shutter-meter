# Working rules

Humans start at [README.md](README.md). These rules are for agents.

## Process

This repository follows OpenSpec; its workflows are in `.agents/skills/`. Tools
come from the flake: run commands inside `nix develop`.

Work inside the [sandbox](docs/agent-sandbox.md), where the repository is at
`/work`. Commit there; a person fetches, reviews and pushes the commits, and opens
the pull request. Do not ask for credentials or try to get around a refused host.

1. Propose a change. Stop for a human to review it before implementing.
2. If the implementation needs to differ from the spec, edit the spec first.
3. Write the check that proves a requirement, then the implementation, then the docs.
4. Have the implementation compared with the specs and save the report as
   `verification.md` in the change. Prefer a session that did not write the implementation.
5. Archive the change on the same branch.
6. For each affected requirement, read it next to its files, then run
   `tools/speccheck.py accept ID`. Accepting states that you compared them; never
   run it only to make the check pass.
7. Run `nix flake check`.

A human approves schematics, layouts, orders and the first power-up of a board.
Never place an order, merge a pull request or change repository rules.

## Where things go

| Content | Place |
|---|---|
| What the system does | `openspec/specs/`, only for things that exist |
| Why it is that way, rejected options | `design.md` of the change |
| Dated research | `openspec/explorations/` |
| Links from requirements to files and evidence | `verification/coverage.toml` |
| How a person uses or builds it | `docs/` |

## Writing comments, specs and docs

Each text must make sense to someone who has only the system it describes.

- Describe the interface, not the occasion for the work. For an Ethernet driver
  written because a user owns a certain router:
  - Bad: "IP stack so this device can connect to a Mikrotik RB2011"
  - Good: "IPv4 over 10/100 Mbit/s Ethernet"
- Name another system only where the interface to it is the subject, or where
  leaving it out would hide a constraint. State that constraint.
  - Good: "Waits 2 us after chip select: the ADC ignores earlier clock edges"
- Do not mention conversations, requests, earlier versions or intentions.
- Do not state as fact anything outside the repository that can change, such as prices or stock.
- How systems work together belongs in `docs/` or in the spec of the whole system.

Express a limit through the property that causes it. "A curtain edge at 7.3 m/s
takes 55 us to cross a 0.4 mm hole" holds for any shutter; "a Nikon F4 edge
takes 55 us" does not explain itself. Name the products a limit was derived
from once, where it is derived.

Archived changes and explorations are dated, so they may describe their time.
All the other rules apply to them.

## Tooling

Use a feature of an existing tool first, then Nix, then Python with tests. Do not
add shell scripts; inline commands in the flake and workflows stay short and free of logic.

## Reproducibility

These rules have no exceptions. The same commit gives the same bytes on any machine.

- Nix is the only program taken from the host. Run everything else, including
  Git, Python and KiCad, from the flake: `nix develop --ignore-environment -c COMMAND`,
  or `nix shell --inputs-from . nixpkgs#NAME` for a tool the shell lacks.
  Plain `nix run nixpkgs#NAME` is not locked.
- Vendor every tool, plugin, library, symbol, footprint, model and other asset
  the project depends on, or lock it by version and hash. Record the source and
  licence of vendored files. A datasheet is cited by document number, revision and hash.
- Build every output that leaves the repository as a flake package. Its content
  must not depend on time, time zone, locale, host name, path, network or random values.
- Prove it: `nix build --rebuild .#NAME` builds a package again and fails if the result differs.
- KiCad writes the local time into its exports and ignores `SOURCE_DATE_EPOCH`.
  Run it under `faketime` with a fixed time and `TZ=UTC`.

## Evidence

- Evidence covers every scenario of its requirement.
- A second agent's opinion is a review, not evidence. Evidence is a test, a
  simulation, a measurement or a cited datasheet.
- Test each check with an input that must fail, and assert the reason for the failure.
