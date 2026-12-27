# Tasks

## 1. Conformance check

- [x] 1.1 Implement `tools/speccheck.py`; `tests/test_speccheck.py` passes
- [x] 1.2 Link every requirement in `verification/coverage.toml`; every named test exists

## 2. Board check

- [x] 2.1 Implement `tools/boardcheck.py`; the known-bad boards fail for the expected reason

## 3. Environment

- [x] 3.1 Provide all tools and checks from `flake.nix`; its checks build
- [x] 3.2 Run the checks on GitHub from `.github/workflows/check.yml`; actionlint and zizmor pass
- [x] 3.3 Add the ruleset, Renovate configuration and licences; Renovate's validator and `reuse lint` pass

## 4. Documentation

- [x] 4.1 Write README, CONTRIBUTING and docs for people, and AGENTS.md for agents; all local links resolve
