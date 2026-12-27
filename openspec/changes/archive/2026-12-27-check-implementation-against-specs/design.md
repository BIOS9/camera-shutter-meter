# Design

## Context

See proposal.md for the motivation. OpenSpec 2.4.1 validates the structure of
specs. Its verify workflow has an agent compare them with the implementation.

## Goals / Non-Goals

- Goal: a merge cannot contain a spec or implementation edit that nobody compared with the other side.
- Non-goal: proving by machine that prose and implementation mean the same. That
  takes executable evidence where possible and judgement elsewhere.

## Decisions

### Fingerprints link each requirement to its files
`verification/coverage.toml` names the implementation and evidence for each
requirement. `coverage.lock` stores hashes of all three parts. A mismatch fails
the check until someone compares them and runs `accept`.

- Advisory agent review alone: rejected, because it can be skipped unnoticed.
- Tests alone: rejected, because a changed requirement leaves old tests passing.

An agent can run `accept` without looking. The lock file's diff and the written
comparison show the reviewer which requirements were claimed to match, and the
evidence tests run regardless.

### The checker reads main specs, not deltas
OpenSpec's maintainers intend to replace delta specs with direct spec edits
(Fission-AI/OpenSpec issue 2348). Reading only `openspec/specs/` keeps the
checker independent of that.

### Changes are archived in the pull request that implements them
OpenSpec recommends archiving after the merge and also documents archiving in
the pull request. Archiving first is what lets the check see the final spec
together with the implementation.

### Main specs describe only what exists
OpenSpec's documentation advises against converting existing requirement
documents in bulk, because such specs go stale. The research stays in
`openspec/explorations/`, and each change brings the requirements it builds.
The part search tools are listed as unowned until a change touches their behaviour.

### The board check reads KiCad's report, not its exit status
The exit status says that something is wrong but not what. In a trial, a board
with two crossing nets and no pads failed only for dangling tracks. The tests
therefore assert the violation type.

### Nix flake for all tools
One lock file fixes every tool version on developer machines and on CI.
Supported systems are x86_64 and aarch64 Linux. Containers were rejected because
they pin an image but not how to rebuild it.

### Licences
AGPL-3.0-or-later for code, CERN-OHL-S-2.0 for hardware and CC-BY-SA-4.0 for
documentation. All three require changes to be shared under the same terms.

## Risks / Trade-offs

- [A file that implements many requirements makes all of them stale] → split large files along spec boundaries.
- [KiCad updates change rule checks] → the update's pull request runs the known-bad boards.
