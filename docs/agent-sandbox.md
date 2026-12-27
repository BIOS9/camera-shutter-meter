# Running an AI agent

An AI agent works in a sandbox: it sees its own clone of the repository, its own
home folder and the programs from the flake. It cannot see your files or your
environment variables. Its programs can connect only to the hosts in
[`hosts.txt`](../tools/agent/hosts.txt); builds are an [exception](#limits). This needs Linux and Nix.

## Set up once

1. Run `claude setup-token` and follow it in the browser. The token uses your
   Claude subscription and works for a year.
2. Run this, paste the token and press Enter. The token is not shown, and only
   you can read the file it is saved in:

       install -D -m 600 /dev/null ~/.config/camera-shutter-meter/claude_token
       bash -c 'read -rsp "Token: " t && echo "$t" > ~/.config/camera-shutter-meter/claude_token'

## Start an agent

In your clone of the repository, with a name for the piece of work:

    nix run .#agent -- filter-design

The first run clones your current branch; other branches and uncommitted changes
are not included.
Later runs with the same name continue with the same clone and home folder. Use
other names to run several agents at once.

The first time, Claude Code asks whether you trust the folder `/work`, which is
the clone. The agent's window layout does not follow when you resize the terminal.

To run something else in the sandbox, add a command: `nix run .#agent -- filter-design bash`.

## Get its work

The agent commits in its clone. When it stops, its commits are saved in a bundle
and the command to fetch them is shown. If you closed the terminal instead, run
`nix run .#agent -- filter-design true` to make the bundle.

    git fetch ~/.local/state/camera-shutter-meter/agents/filter-design/commits.bundle HEAD:refs/heads/agent/filter-design

Review the branch before you run anything from it, then push it yourself.

**Do not run Git, or open an editor that uses Git, inside the agent's folder.**
An agent can change that clone's Git settings, and Git runs commands named in them.

An agent cannot fetch new commits. Start a new name when its clone is out of date.

To remove an agent, delete its folder in `~/.local/state/camera-shutter-meter/agents/`.
Commits you have not fetched are lost.

## Allow another host

Add the host name to `tools/agent/hosts.txt` in your own clone and start the
agent again. Subdomains are not included. Every added host is one more place
that data can be sent to. `proxy.log` in the agent's folder shows refused hosts.

## Limits

- The agent can read its token. If it leaks, others can use up your plan's limits.
- Nix runs builds outside the sandbox. A build that downloads something can reach
  any host, including services on your computer and local network. An agent can
  use this to get around the host list.
- Checking or building the project copies its files to the Nix store, which
  other agents and other users of the computer can read.
- The sandbox shares the kernel, so it does not stop an attack on the kernel itself.
- `tools/digikey.py` and `tools/mouser.py` do not work inside, because they need API keys.

## Problems

| Message | What to do |
|---|---|
| `other users can access …` | Run the `chmod` command shown. |
| `No permissions to create new namespace` or `Creating new namespace failed` | The system does not allow unprivileged user namespaces. Ubuntu restricts them with AppArmor; see its documentation. |
| `this user is in trusted-users` | Remove your user or group from that setting. Nix gives trusted users the power to run commands as root. |
| `the network proxy did not start` | Read the log file named in the message. |
