"""Start an AI agent in a sandbox, in its own clone of the repository.

  agent NAME              start Claude Code as the agent NAME
  agent NAME COMMAND...   run another command in that agent's sandbox

The clone and home folder are kept in ~/.local/state/camera-shutter-meter/agents/NAME.
"""
import argparse
import json
import os
import re
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT = "camera-shutter-meter"


def private_token(path):
    if not path.is_file():
        sys.exit(f"agent: no token file at {path}; see docs/agent-sandbox.md")
    if path.stat().st_mode & 0o077:
        sys.exit(f"agent: other users can access {path}; run: chmod 600 {path}")
    return path


def refuse_trusted_user():
    """A user that the Nix daemon trusts can make it run commands outside any sandbox."""
    info = subprocess.run(["nix", "--extra-experimental-features", "nix-command", "store", "info",
                           "--store", "daemon", "--json"], capture_output=True, text=True)
    if info.returncode:
        sys.exit(f"agent: the Nix daemon does not answer: {info.stderr.strip()}")
    if json.loads(info.stdout).get("trusted") is not False:
        sys.exit("agent: this user is in trusted-users in /etc/nix/nix.conf, so an agent could leave the sandbox")


def prepare(folder, name):
    """Create the agent's folders on its first run.

    Git never runs in the clone afterwards: the agent can change the clone's Git
    settings, and Git runs commands named in them.
    """
    if (folder / "repo").exists():
        return
    (folder / "home").mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.chmod(0o700)
    # The first-run setup needs a host that is not on the list.
    (folder / "home/.claude.json").write_text('{"hasCompletedOnboarding": true}\n')
    top = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        sys.exit("agent: start a new agent from inside the repository")
    with tempfile.TemporaryDirectory(dir=folder) as tmp:
        clone = subprocess.run(["git", "clone", "--quiet", "--no-local", "--single-branch", "--no-tags",
                                "-c", f"user.name=Agent {name}", "-c", f"user.email={name}@agent.invalid",
                                top.stdout.removesuffix("\n"), f"{tmp}/repo"])
        if clone.returncode:
            sys.exit("agent: could not clone the repository")
        os.rename(f"{tmp}/repo", folder / "repo")


def start_proxy(run, log, hosts):
    """Offer a proxy to the listed hosts on the socket run/egress.sock."""
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    (run / "hosts").write_text("".join(f"^{h.replace('.', '[.]')}$\n" for h in hosts))
    (run / "tinyproxy.conf").write_text(
        f'Port {port}\nListen 127.0.0.1\nTimeout 600\nMaxClients 100\nConnectPort 443\n'
        f'Filter "{run}/hosts"\nFilterType ere\nFilterDefaultDeny Yes\nLogFile "{log}"\nLogLevel Connect\n')
    quiet = {"stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL,
             "start_new_session": True}
    helpers = [subprocess.Popen(["tinyproxy", "-d", "-c", run / "tinyproxy.conf"], **quiet)]
    helpers.append(subprocess.Popen(
        ["socat", f"UNIX-LISTEN:{run}/egress.sock,fork", f"TCP:127.0.0.1:{port}"], **quiet))
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline and all(h.poll() is None for h in helpers):
        try:
            socket.create_connection(("127.0.0.1", port), 1).close()
            if (run / "egress.sock").exists():
                return helpers
        except OSError:
            pass
        time.sleep(0.05)
    stop(helpers)
    sys.exit(f"agent: the network proxy did not start; see {log}")


def hand_over(sandbox, bundle):
    """Save the commits as a bundle. Git runs in the sandbox, because the agent controls the clone."""
    bundle.unlink(missing_ok=True)
    with tempfile.NamedTemporaryFile(dir=bundle.parent) as f:
        made = subprocess.run([*sandbox["args"], "git", "bundle", "create", "--quiet", "-", "HEAD"],
                              env=sandbox["env"], stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.DEVNULL)
        if made.returncode == 0:
            os.link(f.name, bundle)
    return made.returncode == 0


def stop(helpers):
    for h in helpers:
        h.terminate()
    for h in helpers:
        h.wait()


def main():
    p = argparse.ArgumentParser(prog="agent", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("hosts", type=Path, help=argparse.SUPPRESS)
    p.add_argument("name", metavar="NAME")
    p.add_argument("command", metavar="COMMAND", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,39}", a.name):
        p.error("NAME may contain only a-z, 0-9 and hyphens")
    token = private_token(Path.home() / ".config" / PROJECT / "claude_token")
    folder = Path.home() / ".local/state" / PROJECT / "agents" / a.name
    refuse_trusted_user()
    prepare(folder, a.name)

    # Closing the terminal must also stop the proxy.
    for sig in (signal.SIGHUP, signal.SIGTERM):
        signal.signal(sig, lambda number, _: sys.exit(128 + number))

    with tempfile.TemporaryDirectory(prefix="agent-") as tmp:
        run = Path(tmp)
        (run / "passwd").write_text(f"agent:x:{os.getuid()}:{os.getgid()}::/home/agent:/bin/sh\n")
        (run / "group").write_text(f"agent:x:{os.getgid()}:\n")
        helpers = start_proxy(run, folder / "proxy.log", a.hosts.read_text().split())
        try:
            # Programs in the sandbox can read the environment bubblewrap was started with.
            command = Path(shutil.which("agent-sandbox"))
            env = {"PATH": str(command.parent), "HOME": "/home/agent", "AGENT_DIR": str(folder),
                   "AGENT_RUN": tmp, "AGENT_TOKEN": str(token),
                   "LANG": os.environ.get("LANG", "C.UTF-8"), "TERM": os.environ.get("TERM", "dumb")}
            sandbox = {"args": [command], "env": env}
            try:
                status = subprocess.run([command, *(a.command or ["claude"])], env=env).returncode
            except KeyboardInterrupt:
                status = 130
            bundle = folder / "commits.bundle"
            handed_over = hand_over(sandbox, bundle)
        finally:
            stop(helpers)
    if handed_over:
        print(f"\nTo fetch this agent's commits: git fetch {bundle} HEAD:refs/heads/agent/{a.name}", file=sys.stderr)
    else:
        print("\nagent: could not collect the agent's commits", file=sys.stderr)
    sys.exit(status)


if __name__ == "__main__":
    main()
