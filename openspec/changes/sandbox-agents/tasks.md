# Tasks

## 1. Settle the unknowns

- [x] 1.1 Try jail.nix with the Nix daemon and a flake check; record in design.md whether it meets the spec
- [x] 1.2 Try tinyproxy with socat over a Unix socket; a listed host loads, an unlisted one and a direct connection fail
- [x] 1.3 Have a person choose the agent's login; record the choice and the hosts it needs in design.md

## 2. Sandbox

- [ ] 2.1 Write a NixOS test for BOX-001 to BOX-003 and BOX-005 to BOX-010 that fails without the sandbox
- [ ] 2.2 Add the sandbox to the flake as `packages.agent`; the test from 2.1 passes
- [ ] 2.3 Link the requirements in `verification/coverage.toml`; `speccheck check` passes after comparison

## 3. Network

- [ ] 3.1 Extend the test with a listed and an unlisted host for BOX-004; it fails without the proxy
- [ ] 3.2 Add the proxy and the host list; the test from 3.1 passes

## 4. Documentation

- [ ] 4.1 Write `docs/agent-sandbox.md`: start it, create the token, run several agents, fetch and push its commits, add a host, known limits, problems
- [ ] 4.2 State in AGENTS.md that agents work inside the sandbox; all local links resolve
