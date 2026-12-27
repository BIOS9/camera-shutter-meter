# The `agent` command: agent.py prepares the folders and the proxy, then starts the sandbox.
{ pkgs }:
let
  # Runs inside the sandbox: gives programs a local port that leads to the proxy.
  entry = pkgs.writeShellScriptBin "entry" ''
    socat TCP-LISTEN:8888,bind=127.0.0.1,fork,reuseaddr UNIX-CONNECT:/run/egress.sock 2>/dev/null &
    until (exec 3<>/dev/tcp/127.0.0.1/8888) 2>/dev/null; do
      kill -0 $! || exit 1
      sleep 0.05
    done
    CLAUDE_CODE_OAUTH_TOKEN=$(< /run/token)
    export CLAUDE_CODE_OAUTH_TOKEN
    exec "$@"
  '';

  settings = pkgs.linkFarm "claude-code-settings" {
    "managed-settings.json" = ./managed-settings.json;
  };

  path = pkgs.lib.makeBinPath (
    with pkgs;
    [
      bashInteractive
      claude-code
      coreutils
      curl
      diffutils
      findutils
      gawk
      git
      gnugrep
      gnused
      nix
      ripgrep
      socat
    ]
  );

  # agent.py sets the AGENT_ variables, LANG and TERM.
  sandbox = pkgs.writeShellScriptBin "agent-sandbox" ''
    args=(
      --unshare-user --unshare-ipc --unshare-pid --unshare-net --unshare-uts --unshare-cgroup
      --new-session --die-with-parent
      --proc /proc --dev /dev --tmpfs /tmp

      --ro-bind /nix/store /nix/store
      --ro-bind /nix/var/nix/daemon-socket /nix/var/nix/daemon-socket
      --ro-bind ${pkgs.bash}/bin/sh /bin/sh
      --ro-bind ${settings} /etc/claude-code
      --ro-bind "$AGENT_RUN/passwd" /etc/passwd
      --ro-bind "$AGENT_RUN/group" /etc/group
      --ro-bind "$AGENT_TOKEN" /run/token
      --bind "$AGENT_RUN/egress.sock" /run/egress.sock
      --bind "$AGENT_DIR/home" /home/agent
      --bind "$AGENT_DIR/repo" /work --chdir /work

      --clearenv
      --setenv PATH ${path}:/bin
      --setenv HOME /home/agent
      --setenv LANG "$LANG"
      --setenv TERM "$TERM"
      --setenv HTTPS_PROXY http://127.0.0.1:8888
      --setenv https_proxy http://127.0.0.1:8888
      --setenv NIX_REMOTE daemon
      --setenv NIX_CONFIG "experimental-features = nix-command flakes"
      --setenv SSL_CERT_FILE ${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt

      # Without these two, the agent could rename /etc or mount over it to replace the settings.
      # The root becomes read-only only after everything is mounted, so this stays last.
      --disable-userns
      --remount-ro /
    )
    exec ${pkgs.lib.getExe pkgs.bubblewrap} "''${args[@]}" -- ${pkgs.lib.getExe entry} "$@"
  '';
in
pkgs.writeShellApplication {
  name = "agent";
  runtimeInputs = [
    pkgs.git
    pkgs.nix
    pkgs.socat
    pkgs.tinyproxy
    sandbox
  ];
  text = ''exec ${pkgs.lib.getExe pkgs.python3} -I ${./agent.py} ${./hosts.txt} "$@"'';
}
