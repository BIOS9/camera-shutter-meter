# Design

## Context

See proposal.md for the motivation. These trials ran on x86_64 Linux with tools
from the flake's nixpkgs revision.

**bubblewrap 0.13.1**, with only `/nix/store`, the Nix daemon socket, the
repository and an empty home folder: host programs, home folder, environment
variables and network were absent. `speccheck` and a flake check build worked.

**sandbox-runtime 0.0.84** (`srt`), told to deny reading `/`: host files were
hidden, but two things failed.
- Flake builds failed, because `srt` blocks `.gitmodules`, which Nix opens.
- A host on the allow list could not be reached. The cause was not found.

**jail.nix** at revision 5e2e48e, with the Nix daemon socket: host programs, home
folder and environment variables were absent, and a flake check build worked. It
starts bubblewrap with an empty network. It keeps two small files in
`~/.local/share/jail.nix` on the host.

**tinyproxy 1.11.3** with `socat` over a Unix socket as the only way out: a listed
host loaded, two unlisted ones got status 403 and a direct connection failed.

**Claude Code 2.1.357 with a token from `claude setup-token`** and
`api.anthropic.com` as the only listed host: a prompt was answered and no MCP
servers were listed. Remote Control refused to start, also without the fixed
settings; the message called the token "limited to inference-only". Without the
fixed settings, Claude Code also tried to reach a Datadog host.

**Git in a repository shared with the sandbox**, with `.git/config` and
`.git/hooks` read-only: code planted from inside ran outside on the next
`git status`, in two ways.
- `.git` was renamed and replaced. Mounting `.git` separately prevented this.
- A `.git/commondir` file pointed Git to another configuration. Mounting `.git`
  separately did not prevent this.

**Git with a separate clone**: planted configuration and hooks did not run when
the clone was fetched from, and did run when Git was used inside the clone.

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

### The flake calls bubblewrap directly

| Candidate | In locked nixpkgs | Assessment |
|---|---|---|
| bubblewrap directly | yes | about 30 options in one list, covered by the test |
| jail.nix | no, would be a flake input | Nix functions that write the bubblewrap call; worked, and was removed again |
| sandbox-runtime | yes | has a host filter, but reads are open by default and Nix failed; its README calls it a research preview |
| ai-jail | no | has a host filter and minimal environment by default; a larger program with its own configuration; not tried |
| nixpak | no | also wraps bubblewrap in Nix; not tried |
| aibox | no | shares the host's network and uses the agent's normal home files |

The first implementation used jail.nix. Its account file helper was unsafe here,
because it keeps files in the home folder, where the agent could replace them
with links to host files. The store and settings protections did not use it
either. The rest did not justify another input in code that protects the host.

### A stock proxy is the only way out
The sandbox gets its own empty network. One Unix socket leads to a proxy outside
that connects only to listed hosts; `tinyproxy` and `socat` are in nixpkgs.
A list inside the sandbox was rejected, because
the agent could change it.

### The agent works in its own clone and hands over a bundle
Sharing one repository with read-only Git settings was rejected after the trial:
Git can be pointed to other settings, and a list of files to protect is never
known to be complete.

Fetching from the clone was rejected too. No planted command ran in the trial,
but an agent can replace `.git` with a link to another repository on the host,
whose commits would then be fetched as the agent's. In the sandbox such a link
leads nowhere, so the bundle is made there.

### No GitHub credentials
The agent commits, and a person fetches and pushes. A token limited to this repository was
rejected, because GitHub would have to be an allowed host, and anything the
agent can read could be published there.

### The agent uses a setup token
The token uses the person's subscription but cannot start Remote Control. A full
login was rejected, because it gives access to the whole account. An API key was
rejected, because it is billed separately; its advantage is a spending limit.

### Each agent has a name
The name selects a clone and a home folder, so several features can be worked on
at once without conflicts. Git worktrees were rejected, because they share one
`.git` folder.

### The agent cannot replace its settings
The root of the sandbox is read-only and new user namespaces are turned off.
Otherwise the agent could rename `/etc`, or mount over it, and supply its own.

### Few programs on the search path
The search path has what an agent needs to edit, commit and run Nix. KiCad and
the other tools come from `nix develop`, so they are listed in one place only.

### The first-run setup is skipped
Claude Code's first-run setup stops when it cannot reach `platform.claude.com`,
which the agent does not need for its work. Listing that host was rejected in
favour of a file in the new home folder that marks the setup as done.

### Tests run in a NixOS virtual machine
nixpkgs' NixOS tests can hold a fake home folder with secrets, a listed host and
an unlisted host, without the internet. An ordinary Nix build is itself
sandboxed, which can prevent bubblewrap from creating its namespaces.

## Risks / Trade-offs

- [The sandbox has no controlling terminal, which stops it from typing into the
  person's terminal] → programs inside are not told when the window is resized.
- [The Nix daemon runs outside and downloads what a build asks for, so a build
  could carry data out] → accepted and documented; removing the daemon would
  prevent building.
- [The agent can read its token, which is valid for a year, and the Claude Code
  documentation does not say how to revoke it] → keep the host list short, and
  treat the token as one that can leak.
- [All agents share the limits of one subscription] → accepted.
- [Evaluating a flake copies its source to the Nix store, which every agent and
  every user can read] → documented.
- [Data can be sent to an allowed host] → keep the list short, and give the
  sandbox nothing worth sending.
- [The agent can edit `flake.nix` and other files that a person then runs] →
  review changes before running them outside the sandbox.
- [Git run inside the agent's clone can run planted code] → fetch from the bundle
  and never use Git in the clone; the documentation says so.
- [`claude-code` has an unfree licence in nixpkgs] → allow that one package by name.
- [Distributions can restrict unprivileged user namespaces] → fail with a clear
  message, and document the setting.

## Open Questions

None.
