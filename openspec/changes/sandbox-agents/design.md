# Design

## Context

See proposal.md for the motivation. Two trials ran on x86_64 Linux with tools
from the flake's nixpkgs revision.

**bubblewrap 0.13.1**, with only `/nix/store`, the Nix daemon socket, the
repository and an empty home folder: host programs, home folder, environment
variables and network were absent. `speccheck` and a flake check build worked.

**sandbox-runtime 0.0.84** (`srt`), told to deny reading `/`: host files were
hidden, but two things failed.
- Flake builds failed, because `srt` blocks `.gitmodules`, which Nix opens.
- A host on the allow list could not be reached. The cause was not found.

## Goals / Non-Goals

- Goal: mistakes, and instructions hidden in files or web pages, cannot reach
  other projects, credentials or arbitrary hosts.
- Goal: host programs cannot be used by accident.
- Non-goal: withstanding a kernel exploit. The sandbox shares the host's kernel.

## Decisions

### The whole agent runs inside
Claude Code's own sandbox covers shell commands only. Its file tools, hooks and
local MCP servers run outside it, according to its documentation.

### bubblewrap, not podman
bubblewrap runs programs straight from the Nix store. Podman would need an image,
which is a second artifact to build, lock and keep in step with the flake.

### jail.nix writes the bubblewrap call, if its trial succeeds

| Candidate | In locked nixpkgs | Assessment |
|---|---|---|
| jail.nix | no, would be a flake input | builds bubblewrap wrappers in Nix and starts from minimal access; **not tried** |
| bubblewrap directly | yes | works in the trial; the options are ours to maintain |
| sandbox-runtime | yes | has a host filter, but reads are open by default and Nix failed; its README calls it a research preview |
| ai-jail | no | has a host filter and minimal environment by default; a larger program with its own configuration; not tried |
| nixpak | no | also wraps bubblewrap in Nix; not tried |
| aibox | no | shares the host's network and uses the agent's normal home files |

If jail.nix cannot meet the spec, the flake calls bubblewrap directly.

### A stock proxy is the only way out
The sandbox gets its own empty network. One Unix socket leads to a proxy outside
that connects only to listed hosts; `tinyproxy` and `socat` are in nixpkgs.
This pairing has not been tried. A list inside the sandbox was rejected, because
the agent could change it.

### Git settings and hooks are read-only
The repository is writable, and Git runs programs named in `.git/config` and
`.git/hooks`. If the agent could write those, its code would run outside the
sandbox the next time a person used Git.

### No GitHub credentials
The agent commits and a person pushes. A token limited to this repository was
rejected, because GitHub would have to be an allowed host, and anything the
agent can read could be published there.

### Tests run in a NixOS virtual machine
nixpkgs' NixOS tests can hold a fake home folder with secrets, a listed host and
an unlisted host, without the internet. An ordinary Nix build is itself
sandboxed, which can prevent bubblewrap from creating its namespaces.

## Risks / Trade-offs

- [The Nix daemon runs outside and downloads what a build asks for, so a build
  could carry data out] → accepted and documented; removing the daemon would
  prevent building.
- [Data can be sent to an allowed host] → keep the list short, and give the
  sandbox nothing worth sending.
- [The agent can edit `flake.nix` and other files that a person then runs] →
  review changes before running them outside the sandbox.
- [`claude-code` has an unfree licence in nixpkgs] → allow that one package by name.
- [Distributions can restrict unprivileged user namespaces] → fail with a clear
  message, and document the setting.

## Open Questions

None that change the specs. The login is decided in task 1.3.
