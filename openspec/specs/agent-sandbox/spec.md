# agent-sandbox Specification

## Purpose

Limits what an AI agent working on this repository can read, run and contact, so that its work uses only locked tools and cannot expose anything else on the computer.

## Requirements

### Requirement: BOX-001 Locked programs only
The sandbox SHALL provide only programs from the Nix store, and its search path SHALL contain only programs chosen by the flake.

#### Scenario: Host has its own copy of a tool
- **WHEN** the host has a program in `/usr/bin` that the flake does not provide
- **THEN** the program does not exist inside the sandbox

### Requirement: BOX-002 Host files are hidden
The sandbox SHALL expose no host files except the agent's clone of the repository, the agent's own home folder, the Nix store, the agent's token and the sockets for the Nix daemon and the network proxy.

#### Scenario: User has credentials in the home folder
- **WHEN** the user's home folder contains an SSH key
- **THEN** no path inside the sandbox leads to it

### Requirement: BOX-003 Clean environment
The sandbox SHALL pass on no environment variables from the host except `LANG` and `TERM`.

#### Scenario: Shell holds a token
- **WHEN** the sandbox is started from a shell in which `GITHUB_TOKEN` is set
- **THEN** the variable is not set inside the sandbox

### Requirement: BOX-004 Listed hosts only
Programs in the sandbox, other than builds that the Nix daemon runs for them, SHALL be able to connect only to hosts on the list, and SHALL NOT be able to change the list in effect.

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
The agent SHALL work in its own clone of the branch it was started from, and the sandbox SHALL give no access to the clone it was made from. When the start command ends, it SHALL hand over the agent's commits as a Git bundle that was made inside the sandbox.

#### Scenario: Agent commits
- **WHEN** the agent edits a file and commits it, and the start command ends
- **THEN** a person can fetch the commit from the bundle into their own repository

#### Scenario: Agent plants Git settings
- **WHEN** a program in the sandbox adds commands to the clone's Git configuration and hooks, and a person then fetches from the bundle
- **THEN** none of those commands run outside the sandbox

#### Scenario: Agent points its clone at another repository
- **WHEN** a program in the sandbox replaces the clone's `.git` with a link to another repository on the host
- **THEN** no bundle is handed over

### Requirement: BOX-006 Separate agents
Each named agent SHALL have its own clone and its own home folder. Both SHALL persist between runs, and the home folder SHALL start with only a file that skips Claude Code's first-run setup.

#### Scenario: Second run
- **WHEN** an agent writes a file in its home folder and is started again under the same name
- **THEN** the file is still present

#### Scenario: Two agents at once
- **WHEN** two agents with different names run at the same time
- **THEN** neither can read the other's clone or home folder

#### Scenario: User has personal agent settings
- **WHEN** the user has agent settings or memory in their own home folder
- **THEN** the agent in the sandbox does not see them

### Requirement: BOX-007 No unprotected fallback
The start command SHALL exit with an error without starting the agent when any part of the sandbox cannot be set up, or when the Nix daemon trusts the user. A trusted user can make the daemon run commands outside any sandbox.

#### Scenario: Namespaces are unavailable
- **WHEN** the host does not allow the namespaces that the sandbox needs
- **THEN** the command names the cause and the agent does not start

#### Scenario: Proxy does not start
- **WHEN** the network proxy cannot be started
- **THEN** the command names the proxy's log file and the agent does not start

#### Scenario: Trusted user
- **WHEN** the user is one of the Nix daemon's trusted users
- **THEN** the command says so and the agent does not start

### Requirement: BOX-008 Project checks work
The sandbox SHALL be able to run the project's flake checks.

#### Scenario: Agent checks its work
- **WHEN** a flake check is built in the sandbox on an unmodified repository whose dependencies are in the Nix store
- **THEN** it passes

### Requirement: BOX-009 Limited login
The sandbox SHALL give the agent only a long-lived Claude Code token, read from a file outside the repository, and SHALL refuse to start if other users can read that file.

#### Scenario: Token file is private
- **WHEN** the token file is readable by its owner only
- **THEN** the agent starts with that token

#### Scenario: Token file is readable by others
- **WHEN** the token file is readable by its group or by everyone
- **THEN** the command names the file and the agent does not start

### Requirement: BOX-010 Fixed agent settings
The sandbox SHALL turn off Remote Control, claude.ai connectors, artifacts, nonessential traffic and updates in Claude Code, and the agent SHALL NOT be able to change these settings.

#### Scenario: Agent edits the settings
- **WHEN** a program in the sandbox writes to the managed settings file
- **THEN** the write fails
