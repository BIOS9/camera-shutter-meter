# Running an AI agent

An AI agent works in a sandbox: it sees its own clone of the repository, its own
home folder and the programs from the flake. It cannot see your files or your
environment variables, and it can connect only to the hosts in
[`hosts.txt`](../tools/agent/hosts.txt). This needs Linux and Nix.

## Set up once

1. Run `claude setup-token` and follow it in the browser. The token uses your
   Claude subscription and works for a year.
2. Create a file that only you can read, then paste the token into it as one line:

       install -D -m 600 /dev/null ~/.config/camera-shutter-meter/claude_token
       nano ~/.config/camera-shutter-meter/claude_token

## Start an agent

In your clone of the repository, with a name for the piece of work:

    nix run .#agent -- filter-design

The first run clones your current commit; uncommitted changes are not included.
Later runs with the same name continue with the same clone and home folder. Use
other names to run several agents at once.

To run something else in the sandbox, add a command: `nix run .#agent -- filter-design bash`.

## Get its work

The agent commits in its clone. When it stops, the command to fetch the commits is shown:

    git fetch ~/.local/state/camera-shutter-meter/agents/filter-design/repo HEAD:refs/heads/agent/filter-design

Review the branch before you run anything from it, then push it yourself.

**Do not run Git, or open an editor that uses Git, inside the agent's folder.**
An agent can change that clone's Git settings, and Git runs commands named in
them. Fetching from the clone is safe.

An agent cannot fetch new commits. Start a new name when its clone is out of date.

To remove an agent, delete its folder in `~/.local/state/camera-shutter-meter/agents/`.
Commits you have not fetched are lost.

## Allow another host

Add the host name to `tools/agent/hosts.txt` in your own clone and start the
agent again. Subdomains are not included. Every added host is one more place
that data can be sent to. `proxy.log` in the agent's folder shows refused hosts.

## Limits

- The agent can read its token. If it leaks, others can use up your plan's limits.
- Nix downloads outside the sandbox, so a build started by the agent can reach any host.
- The sandbox shares the kernel, so it does not stop an attack on the kernel itself.
- `tools/digikey.py` and `tools/mouser.py` do not work inside, because they need API keys.

## Problems

| Message | What to do |
|---|---|
| `other users can access …` | Run the `chmod` command shown. |
| `No permissions to create new namespace` or `Creating new namespace failed` | The system does not allow unprivileged user namespaces. Ubuntu restricts them with AppArmor; see its documentation. |
| `the network proxy did not start` | Read the log file named in the message. |
