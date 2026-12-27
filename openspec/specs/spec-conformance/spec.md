# spec-conformance Specification

## Purpose

Detects when a requirement, the files that implement it and the evidence for it have not been compared with each other in their present form.

## Requirements

### Requirement: SPEC-001 Complete links
The check SHALL fail unless every requirement in the main specs has a unique ID and names at least one existing implementation file, and every requirement marked verified also names existing evidence.

#### Scenario: Requirement without a link
- **WHEN** a main spec contains a requirement that has no coverage entry
- **THEN** the check fails and names the requirement

#### Scenario: Evidence test does not exist
- **WHEN** a coverage entry names a test function that is not in the named file
- **THEN** the check fails and names the test

### Requirement: SPEC-002 Stale comparison
The check SHALL fail when the text of a requirement, its implementation files or its evidence files differ from those recorded at the last comparison.

#### Scenario: Only the implementation changes
- **WHEN** an implementation file is edited and its requirement is not
- **THEN** the check fails and names the requirement and the part that changed

#### Scenario: Only the requirement changes
- **WHEN** a requirement is edited and its implementation is not
- **THEN** the check fails and names the requirement and the part that changed

#### Scenario: Ignored file appears
- **WHEN** a file that git ignores is created in a folder that belongs to a requirement
- **THEN** the result of the check does not change

#### Scenario: Comparison is recorded
- **WHEN** the requirement is accepted after a comparison
- **THEN** the check passes

### Requirement: SPEC-003 No unspecified implementation
The check SHALL fail when a file under `hardware/`, `firmware/`, `host/` or `tools/` neither implements a requirement nor is listed as unowned.

#### Scenario: Unlinked file
- **WHEN** a file is added under `tools/` without a coverage entry
- **THEN** the check fails and names the file

### Requirement: SPEC-004 Changes carry their record
The pull request check SHALL fail when implementation files or main specs change without a newly archived OpenSpec change that contains a written verification report.

#### Scenario: Implementation changes alone
- **WHEN** a pull request edits a file under `tools/` and archives no change
- **THEN** the check fails and names the file

#### Scenario: Report is missing
- **WHEN** a pull request archives a change that has no `verification.md`
- **THEN** the check fails and names the change

### Requirement: SPEC-005 Finished changes are archived
The check SHALL fail when an active change has only completed tasks.

#### Scenario: Last task is completed
- **WHEN** every task of an active change is marked complete
- **THEN** the check fails and names the change

### Requirement: SPEC-006 Wording without a point in time
The check SHALL fail when a main spec or a user document contains wording from its list of terms that refer to an earlier state or an intention.

#### Scenario: Document announces a feature
- **WHEN** a user document announces a feature that does not exist, using a listed term
- **THEN** the check fails and names the file, line and word

### Requirement: SPEC-007 Release evidence
The release check SHALL fail unless every requirement is marked verified.

#### Scenario: Requirement lacks complete evidence
- **WHEN** a requirement is marked implemented
- **THEN** the release check fails and names it, while the ordinary check passes
