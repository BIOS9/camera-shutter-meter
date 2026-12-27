# Check implementation against specs

## Why

Specs are only useful while they match what is built. OpenSpec's own comparison
is advisory and leaves no trace, so nothing stops a merge in which a spec and
its implementation disagree.

## What Changes

- Every requirement is linked to the files that implement it and to its evidence.
- Continuous integration fails when either side changes without a new comparison.
- Each implementation change arrives with an archived OpenSpec change and a written comparison.
- Boards and schematics are checked with KiCad's rule checks.
- All tools come from a Nix flake, and the same checks run locally and on GitHub.

## Capabilities

### New Capabilities
- `spec-conformance`: detects disagreement between specs, implementation and evidence
- `board-rule-checks`: runs KiCad's rule checks and reports every violation

### Modified Capabilities

None.

## Impact

Adds `flake.nix`, `tools/speccheck.py`, `tools/boardcheck.py`, `tests/`,
`verification/`, GitHub workflows and licences. The existing part search tools
are unchanged.
