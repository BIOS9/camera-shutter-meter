# Design

## Decisions

### Call KiCad directly
`kicad-cli pcb drc --exit-code-violations --schematic-parity` and
`kicad-cli sch erc --exit-code-violations` failed on each faulty test file and
passed the clean one, so the wrapper added nothing needed. The repository
contains no board, so there is nothing to run them on.

### Keep a small fingerprint check
Doorstop offers the same fingerprints for requirements and referenced files.
It stores each requirement in its own file, so using it means leaving OpenSpec
or keeping requirements twice. OpenSpec was preferred for its change workflow.

### Remove the minor rules
Unlinked files, time-bound wording and unarchived finished changes are left to
review. Status values and the release check are replaced by requiring evidence
for every requirement.

### Host settings stay on the host
Branch protection is a choice made for one hosted copy. A fork can choose
differently, and a copy in the repository goes stale unnoticed.
