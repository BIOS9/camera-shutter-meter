# Verification

Compared by the same agent session that wrote the implementation, so this is
not an independent review.

| Requirement | Files read | Result |
|---|---|---|
| SPEC-001 | `requirements`, `entry_errors`, `check` in tools/speccheck.py | matches |
| SPEC-002 | `files_under`, `fingerprint`, `check`, `accept` | mismatch corrected: files ignored by git changed the fingerprint |
| SPEC-003 | `check`, `IMPLEMENTATION` | matches |
| SPEC-004 | `pr_errors`, `git_changes` | matches, see limit 1 |
| SPEC-005 | `check` | matches |
| SPEC-006 | `check`, `PRESENT_TENSE` | mismatch corrected: README.md and CONTRIBUTING.md were not checked |
| SPEC-007 | `main` | matches |
| BOARD-001 | `violations`, `sources`, `main` in tools/boardcheck.py | matches, see limit 2 |
| BOARD-002 | `violations` | matches; the test did not check that the error names the file, corrected |

## Limits

1. The pull request check accepts any newly archived change. It cannot tell
   whether that change describes the edited files; the reviewer has to.
2. A schematic is checked only when a project file of the same name is beside
   it. That is how sub-sheets are told apart from top sheets.
3. `accept` records a claim that a comparison took place. It does not prove it.

## Not run

The GitHub workflow and ruleset have only been checked for syntax, because the
repository has no GitHub remote. Only x86_64 Linux was tested.
