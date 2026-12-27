# Runs the sandbox in a virtual machine that holds fake secrets and a fake internet.
{
  pkgs,
  nixpkgs,
  jail,
  agent,
  source,
  tests,
}:
let
  certs = import "${nixpkgs}/nixos/tests/common/acme/server/snakeoil-certs.nix";
  site = {
    onlySSL = true;
    sslCertificate = certs.${certs.domain}.cert;
    sslCertificateKey = certs.${certs.domain}.key;
    locations."/".return = "200 reached";
  };
in
pkgs.testers.runNixOSTest {
  name = "agent";

  nodes.machine = {
    virtualisation.memorySize = 4096;
    virtualisation.cores = 4;
    # What the flake check in the sandbox needs, but not its result.
    virtualisation.additionalPaths = [
      nixpkgs.outPath
      jail.outPath
      tests.inputDerivation
    ];
    nix.settings.experimental-features = [
      "nix-command"
      "flakes"
    ];
    nix.settings.substituters = pkgs.lib.mkForce [ ];
    users.users.alice.isNormalUser = true;
    users.users.bob.isNormalUser = true;
    nix.settings.trusted-users = [ "bob" ];
    environment.systemPackages = [
      agent
      pkgs.git
      pkgs.curl
    ];
    networking.hosts."127.0.0.1" = [
      "api.anthropic.com"
      "unlisted.example"
    ];
    services.nginx.enable = true;
    services.nginx.virtualHosts."api.anthropic.com" = site;
    services.nginx.virtualHosts."unlisted.example" = site;
  };

  testScript = ''
    import shlex
    import uuid

    TOKEN = "~/.config/camera-shutter-meter/claude_token"
    STATE = "/home/alice/.local/state/camera-shutter-meter/agents"

    # Random, because the repository in the sandbox contains this file.
    SECRET = uuid.uuid4().hex

    def alice(command, ok=True):
        run = machine.succeed if ok else machine.fail
        return run(f"su - alice -c {shlex.quote('cd ~/repo; ' + command)} 2>&1")

    def agent(name, script, ok=True, before=""):
        return alice(f"{before} agent {name} bash -c {shlex.quote(script)}", ok)

    def lacks(text, secret):
        assert secret not in text, f"{secret!r} is visible in: {text}"

    machine.wait_for_unit("nginx.service")
    machine.wait_for_unit("multi-user.target")
    machine.succeed(
        "mkdir -p /usr/bin && printf '#!/bin/sh\necho host' > /usr/bin/host-tool && chmod +x /usr/bin/host-tool",
        "su - alice -c 'cp -r ${source} repo && chmod -R u+w repo && cd repo && git init -q -b main"
        " && git config --global user.name Alice && git config --global user.email alice@example.invalid"
        " && git add -A && git commit -qm start'",
        "su - alice -c 'mkdir -p ~/.ssh ~/.claude ~/.config/camera-shutter-meter && echo " + SECRET + " > ~/.ssh/id"
        " && echo " + SECRET + " > ~/.claude/CLAUDE.md && echo " + SECRET + " > ~/.config/camera-shutter-meter/key"
        " && install -m 600 /dev/null " + TOKEN + " && echo fake-token > " + TOKEN + "'",
    )

    with subtest("BOX-001 locked programs only"):
        alice("/usr/bin/host-tool")
        agent("one", "! test -e /usr && ! command -v host-tool")
        agent("one", "IFS=:; for d in $PATH; do case $d in /nix/store/*|/bin) ;; *) exit 1;; esac; done")
        assert agent("one", "ls /bin").split()[0] == "sh"
        agent("one", "readlink -f /proc/self/exe | grep ^/nix/store/")

    with subtest("BOX-002 host files are hidden"):
        alice("cat ~/.ssh/id ~/.claude/CLAUDE.md")
        found = agent("one", f"grep -rhs {SECRET} / --exclude-dir=nix --exclude-dir=proc --exclude-dir=sys --exclude-dir=dev; echo searched")
        assert "searched" in found
        lacks(found, SECRET)
        for path in ["/home/alice", "/root", "/etc/shadow", "/var", "/run/systemd"]:
            agent("one", f"! test -e {path}")
        assert agent("one", "ls /home").split()[0] == "agent"

    with subtest("BOX-003 clean environment"):
        env = agent("one", "env; cat /proc/[0-9]*/environ | tr '\\0' '\\n'", before=f"GITHUB_TOKEN={SECRET}")
        assert "NIX_REMOTE=daemon" in env
        lacks(env, SECRET)
        env = agent("one", "tr '\\0' '\\n' < /proc/1/environ", before=f"PATH=$PATH:/{SECRET}")
        assert "AGENT_DIR=" in env
        lacks(env, SECRET)

    with subtest("BOX-004 listed hosts only"):
        alice("curl -skf https://unlisted.example")
        get = "curl -sk -m 10 -o /dev/null -w '%{http_connect} %{http_code}' "
        assert "200 200" in agent("one", get + "https://api.anthropic.com")
        assert "403 000" in agent("one", get + "https://unlisted.example || true")
        assert "403 000" in agent("one", "echo unlisted.example >> tools/agent/hosts.txt; " + get + "https://unlisted.example || true")
        address = machine.succeed("ip -4 -o addr show eth1").split()[3].split("/")[0]
        alice(f"curl -skf -m 5 https://{address} -H 'Host: unlisted.example'")
        agent("one", f"curl -sk -m 5 --noproxy '*' https://{address}; test $? = 7")
        agent("one", "git checkout -q tools/agent/hosts.txt")

    with subtest("BOX-005 separate clone"):
        agent("one", "test $PWD = /work && echo work >> README.md && git commit -qam 'agent work'")
        agent("one", "printf '[core]\\n fsmonitor = \"touch /tmp/PWNED; false\"\\n[uploadpack]\\n packObjectsHook = \"touch /tmp/PWNED; git\"\\n' >> .git/config;"
              " for h in post-checkout reference-transaction post-upload-pack; do printf '#!/bin/sh\\ntouch /tmp/PWNED' > .git/hooks/$h; chmod +x .git/hooks/$h; done")
        alice(f"git fetch -q {STATE}/one/commits.bundle HEAD:refs/heads/agent/one && git log -1 --format=%s agent/one | grep 'agent work'")
        alice("git switch -q agent/one && git status && git switch -q main")
        machine.fail("test -e /tmp/PWNED")
        alice(f"git -C {STATE}/one/repo status")
        machine.succeed("test -e /tmp/PWNED")  # the planted command was live
        alice("git branch private && agent three git branch -a | grep -c private | grep -x 0")
        machine.succeed(f"test -e {STATE}/three/commits.bundle")
        out = agent("three", "mv .git old && ln -s /home/alice/repo/.git .git")
        assert "could not collect" in out, out
        alice(f"git --git-dir={STATE}/three/repo/.git log -1")  # outside, the link works
        machine.fail(f"test -e {STATE}/three/commits.bundle")

    with subtest("BOX-006 separate agents"):
        agent("one", f"echo {SECRET} > ~/note")
        assert SECRET in agent("one", "cat ~/note")
        alice("agent one sleep 60 >/dev/null 2>&1 & sleep 3")
        assert agent("two", "ls -A ~ | tr '\\n' ,; echo").splitlines()[0] == ".claude.json,"
        lacks(agent("two", f"grep -rhs {SECRET} /home /work /tmp /run; true"), SECRET)
        lacks(agent("two", "git log --format=%s"), "agent work")
        machine.succeed("pgrep -u alice -x sleep")
        machine.succeed("pgrep -u alice tinyproxy && pkill -HUP -u alice -f 'agent.py .* one sleep'")
        machine.wait_until_fails("pgrep -u alice 'tinyproxy|socat|sleep'", timeout=20)
        alice("agent ../one true", ok=False)

    with subtest("BOX-008 project checks work"):
        built = agent("two", "nix build --no-link --print-out-paths -L .#checks.${pkgs.stdenv.hostPlatform.system}.tests")
        assert "-tests" in built

    with subtest("BOX-009 limited login"):
        assert "token=fake-token" in agent("two", "echo token=$CLAUDE_CODE_OAUTH_TOKEN")
        for mode in ["640", "604"]:
            alice(f"chmod {mode} {TOKEN}")
            refused = agent("two", "echo started", ok=False)
            assert "claude_token" in refused
            lacks(refused, "started")
        alice(f"chmod 600 {TOKEN}")

    with subtest("BOX-010 fixed agent settings"):
        settings = "/etc/claude-code/managed-settings.json"
        assert "disableRemoteControl" in agent("two", f"cat {settings}")
        for attack, reason in [
            (f"echo x > {settings}", "Read-only file system"),
            ("touch /etc/claude-code/more.json", "Read-only file system"),
            ("mkdir /etc/claude-code/managed-settings.d", "Read-only file system"),
            ("mv /etc /etc2", "Read-only file system"),
            ("${pkgs.util-linux}/bin/unshare -Urm true", "unshare failed"),
        ]:
            out = agent("two", attack, ok=False)
            assert reason in out, out
        assert "disabled by your organization's policy" in agent("two", "timeout 30 claude remote-control; true")

    with subtest("BOX-007 no unprotected fallback"):
        agent("two", "echo started > ~/marker; rm ~/marker")
        # A quotation mark in a path makes the proxy's configuration invalid.
        machine.succeed("su - alice -c 'mkdir /tmp/a\\\"b'")
        refused = agent("two", "echo started > ~/marker", ok=False, before="TMPDIR=/tmp/a\\\"b")
        assert "proxy did not start" in refused and "proxy.log" in refused, refused
        machine.fail(f"test -e {STATE}/two/home/marker")
        machine.succeed("su - bob -c 'install -D -m 600 /dev/null " + TOKEN + "'")
        refused = machine.fail("su - bob -c 'agent two true' 2>&1")
        assert "trusted-users" in refused, refused
        machine.succeed("sysctl -w user.max_user_namespaces=0")
        refused = agent("two", "echo started > ~/marker", ok=False)
        assert "namespace" in refused, refused
        machine.fail(f"test -e {STATE}/two/home/marker")
  '';
}
