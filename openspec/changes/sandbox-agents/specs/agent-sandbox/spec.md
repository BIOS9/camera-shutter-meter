# Spec Delta

## Purpose

Limits what an AI agent working on this repository can read, run and contact, so that its work uses only locked tools and cannot expose anything else on the computer.

## ADDED Requirements

### Requirement: BOX-001 Locked programs only
The sandbox SHALL provide only programs from the Nix store, and its search path SHALL contain only programs chosen by the flake.

#### Scenario: Host has its own copy of a tool
- **WHEN** the host has a program in `/usr/bin` that the flake does not provide
- **THEN** the program does not exist inside the sandbox

### Requirement: BOX-002 Host files are hidden
The sandbox SHALL expose no host files except the agent's clone of the repository, the agent's own home folder, the Nix store and the sockets for the Nix daemon and the network proxy.

#### Scenario: User has credentials in the home folder
- **WHEN** the user's home folder contains an SSH key
- **THEN** no path inside the sandbox leads to it

### Requirement: BOX-003 Clean environment
The sandbox SHALL pass on no environment variables from the host except those on a list in the flake.

#### Scenario: Shell holds a token
- **WHEN** the sandbox is started from a shell in which `GITHUB_TOKEN` is set
- **THEN** the variable is not set inside the sandbox

### Requirement: BOX-004 Listed hosts only
Programs in the sandbox SHALL be able to connect only to hosts on the list, and SHALL NOT be able to change the list in effect.

#### Scenario: Listed host
- **WHEN** a program requests a listed host over HTTPS through the proxy
- **THEN** the connection succeeds

#### Scenario: Unlisted host
- **WHEN** a program requests a host that is not on the list
- **THEN** the proxy refuses the connection

#### Scenario: Proxy is bypassed
- **WHEN** a program connects directly to an IP address
- **THEN** the connection fails

#### Scenario: List is edited from inside
- **WHEN** a program in the sandbox adds a host to the list in the repository
- **THEN** the running sandbox still refuses that host

### Requirement: BOX-005 Separate clone
The agent SHALL work in its own clone of the repository, and the sandbox SHALL give no access to the clone it was made from.

#### Scenario: Agent commits
- **WHEN** the agent edits a file and commits it
- **THEN** a person can fetch the commit from the clone into their own repository

#### Scenario: Agent plants Git settings
- **WHEN** a program in the sandbox adds commands to the clone's Git configuration and hooks, and a person then fetches from the clone
- **THEN** none of those commands run

### Requirement: BOX-006 Separate agent home
The agent's home folder SHALL persist between runs, SHALL be used for this repository only, and SHALL start empty.

#### Scenario: Second run
- **WHEN** the agent logs in and the sandbox is started again
- **THEN** the login is still present

#### Scenario: User has personal agent settings
- **WHEN** the user has agent settings or memory in their own home folder
- **THEN** the agent in the sandbox does not see them

### Requirement: BOX-007 No unprotected fallback
The start command SHALL exit with an error without starting the agent when any part of the sandbox cannot be set up.

#### Scenario: Namespaces are unavailable
- **WHEN** the host does not allow the namespaces that the sandbox needs
- **THEN** the command names the cause and the agent does not start

### Requirement: BOX-008 Project checks work
The sandbox SHALL be able to run the project's flake checks.

#### Scenario: Agent checks its work
- **WHEN** a flake check is built in the sandbox on an unmodified repository whose dependencies are in the Nix store
- **THEN** it passes
