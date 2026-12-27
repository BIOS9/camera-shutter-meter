# Simplify the conformance check

## Why

The checks contain custom code that duplicates existing tools or adds rules of
little value, and the repository carries settings that belong to its host.

## What Changes

- **BREAKING** Remove the board check. `kicad-cli` with `--exit-code-violations` does the same.
- **BREAKING** Reduce the conformance check to stale comparisons and archived changes.
- Remove the GitHub branch rules and administrator instructions.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `spec-conformance`: fewer rules, and evidence is required for every requirement
- `board-rule-checks`: retired

## Impact

`tools/speccheck.py`, its tests, `verification/coverage.toml`, `flake.nix`, CONTRIBUTING.md and AGENTS.md.
