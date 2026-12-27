# Verification

Compared by the same agent session that wrote the implementation, so this is
not an independent review.

| Requirement | Files read | Result |
|---|---|---|
| SPEC-001 | `requirements`, `entry_errors`, `check` in tools/speccheck.py | matches |
| SPEC-002 | `files_under`, `fingerprint`, `check`, `accept` | unchanged, matches |
| SPEC-004 | `pr_errors`, `git_changes` | unchanged, matches |
| SPEC-003, SPEC-005, SPEC-006, SPEC-007 | tools/speccheck.py | behaviour is gone |
| BOARD-001, BOARD-002 | flake.nix, tools/ | behaviour is gone |

## Limit

No check runs KiCad. A change that adds a board also has to add that check.
