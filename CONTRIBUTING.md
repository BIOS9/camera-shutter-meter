# Contributing

## Set up

You need Linux (or WSL on Windows) and [Nix](https://nixos.org/download/) with
[flakes enabled](https://wiki.nixos.org/wiki/Flakes). Nix provides every other tool,
including KiCad:

    nix develop

Use the tools from this shell and not ones installed on your system, so that
everyone gets the same result. Anything new the project needs is either added to
`flake.nix` or stored in the repository.

To have an AI agent do the work, start it [in its sandbox](docs/agent-sandbox.md).

## Make a change

Specs in `openspec/specs/` say what the project does, and each change to the
project starts there. [OpenSpec](https://github.com/Fission-AI/OpenSpec)
describes the method; the short version is:

1. Create a branch.
2. Write a proposal in `openspec/changes/<name>/` with the spec changes, or have
   an AI assistant draft it. Review it before building anything.
3. Build it, with tests and documentation.
4. Compare the result with the specs. Write what you found in `verification.md`
   in the change folder.
5. Run `openspec archive <name>`, which updates the main specs.
6. Link each new requirement to its files in `verification/coverage.toml`, then
   run `tools/speccheck.py accept <ID>` for each requirement you compared.
7. Run the checks and open a pull request.

A fix to documentation only needs steps 1 and 7.

## Run the checks

    nix flake check
    nix run .#speccheck -- pr origin/main

GitHub runs the same two commands.

| Message | Meaning |
|---|---|
| `... changed since the last comparison` | a requirement or its files changed; compare them, then accept |
| `changed without an archived OpenSpec change` | the pull request needs steps 2 to 5 |
