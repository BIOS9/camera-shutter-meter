# Tasks

## 1. Conformance check

- [x] 1.1 Reduce `tools/speccheck.py` and `verification/coverage.toml`; `tests/test_speccheck.py` passes

## 2. Removals

- [x] 2.1 Remove the board check, its tests and its flake entry; `nix flake check` passes
- [x] 2.2 Remove the branch rules and administrator instructions; no file refers to them

## 3. Documentation

- [x] 3.1 Update CONTRIBUTING.md and AGENTS.md to the remaining rules; all local links resolve
