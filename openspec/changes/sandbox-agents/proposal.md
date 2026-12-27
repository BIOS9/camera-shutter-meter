# Sandbox agents

## Why

An AI agent started normally can read every file its user can, use any program
installed on the computer and send data anywhere. Written rules do not prevent
that, and work that depends on one computer's programs is not reproducible.

## What Changes

- `nix run .#agent -- NAME` starts an AI agent in a sandbox that contains its own
  clone of the repository, the flake's tools and an otherwise empty home folder.
- Network access is limited to a list of hosts kept in the repository.
- Several agents can run at once, each with its own clone and home folder.
- The agent has a token that only works for model requests, and holds no GitHub or supplier credentials. A
  person fetches its commits, reviews them and pushes.

## Capabilities

### New Capabilities
- `agent-sandbox`: what an agent working on this repository can reach

### Modified Capabilities

None.

## Impact

- Adds a flake package, a host list and a virtual machine test.
- `tools/digikey.py` and `tools/mouser.py` do not work inside the sandbox, because
  they need API keys. A person runs them outside.
- An agent starts without personal settings, plugins or memory. What it needs to
  know about the project has to be in the repository.
- Out of scope: sandboxing people's own shells, and agents on macOS or Windows.
