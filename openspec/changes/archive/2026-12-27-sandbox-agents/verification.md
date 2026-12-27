# Verification

A separate session, a Claude agent running in this sandbox, compared the first
implementation with the specs by reading. It found eight problems, all resolved
below. The session that wrote the implementation then compared the result again,
so the resolutions have not been reviewed independently.

| Finding | Resolution |
|---|---|
| A user the Nix daemon trusts can leave the sandbox | the agent does not start for such a user (BOX-007) |
| Builds by the Nix daemon are not limited by the host list | stated in BOX-004 and the guide |
| `.git` can be linked to another host repository, which a fetch then follows; reproduced | commits are bundled inside the sandbox (BOX-005) |
| The host's `PATH` was passed on | only `LANG` and `TERM` are passed on (BOX-003) |
| Flake sources in the Nix store can be read by other agents | stated in the guide |
| All local branches were cloned | only the current branch is cloned (BOX-005) |
| One attack in the test failed for an unrelated reason | removed; the others assert the reason |
| BOX-002 did not list the token | listed |

The implementation was then changed from jail.nix to calling bubblewrap directly,
and all results below are from after that change.

## Results

`tests/agent.nix` passes for BOX-001 to BOX-010. Fifteen variants, each with one
protection removed, all failed the test:

| Requirement | Protection removed |
|---|---|
| BOX-001 | host `/usr` made visible |
| BOX-002 | user's home folder made visible |
| BOX-003 | host environment passed on; host `PATH` passed on |
| BOX-004 | proxy allows every host; host network shared |
| BOX-005 | bundle made outside the sandbox; all branches cloned |
| BOX-006 | one folder for all agents |
| BOX-007 | command run without the sandbox after a failure; trusted user accepted; proxy failure ignored |
| BOX-009 | token file mode ignored |
| BOX-010 | writable root; user namespaces allowed |

With a real token, Claude Code answered in a terminal and made a commit that was
fetched from the bundle. It connected only to `api.anthropic.com`; its attempts to reach
`github.com` and `downloads.claude.ai` were refused.

## Limits

- Of the settings in BOX-010, only Remote Control was tested for its effect.
- The guide's Ubuntu advice was not tried on Ubuntu.
