# Spec Delta

## MODIFIED Requirements

### Requirement: SPEC-001 Complete links
The check SHALL fail unless every requirement in the main specs has a unique ID and names at least one existing implementation file and existing evidence.

#### Scenario: Requirement without a link
- **WHEN** a main spec contains a requirement that has no coverage entry
- **THEN** the check fails and names the requirement

#### Scenario: Requirement without evidence
- **WHEN** a coverage entry names no evidence
- **THEN** the check fails and names the requirement

#### Scenario: Evidence test does not exist
- **WHEN** a coverage entry names a test function that is not in the named file
- **THEN** the check fails and names the test

## REMOVED Requirements

### Requirement: SPEC-003 No unspecified implementation
**Reason**: Left to review.
**Migration**: None.

### Requirement: SPEC-005 Finished changes are archived
**Reason**: Left to review.
**Migration**: None.

### Requirement: SPEC-006 Wording without a point in time
**Reason**: Left to review; a word list cannot judge meaning.
**Migration**: None.

### Requirement: SPEC-007 Release evidence
**Reason**: Every requirement needs evidence, so a separate release check has nothing to add.
**Migration**: Use the ordinary check.
