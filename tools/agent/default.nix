# The `agent` command: agent.py prepares the folders and the proxy, then starts the sandbox.
{ pkgs, jail }:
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

  sandbox =
    jail.lib.extend
      {
        inherit pkgs;
        # The default fake-passwd is left out: it keeps its files in the home folder,
        # where the agent could replace them with links to host files.
        basePermissions = c: [ c.base ];
      }
      "agent-sandbox"
      entry
      (
        c: with c; [
          (add-pkg-deps (
            with pkgs;
            [
              bashInteractive
              claude-code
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
          ))
          (readonly "/nix/store")
          (readonly "/nix/var/nix/daemon-socket")
          (rw-bind (noescape ''"$AGENT_DIR/repo"'') "/work")
          (rw-bind (noescape ''"$AGENT_DIR/home"'') "/home/agent")
          (rw-bind (noescape ''"$AGENT_RUN/egress.sock"'') "/run/egress.sock")
          (ro-bind (noescape ''"$AGENT_RUN/passwd"'') "/etc/passwd")
          (ro-bind (noescape ''"$AGENT_RUN/group"'') "/etc/group")
          (ro-bind (noescape ''"$AGENT_TOKEN"'') "/run/token")
          (ro-bind "${settings}" "/etc/claude-code")
          (set-env "HTTPS_PROXY" "http://127.0.0.1:8888")
          (set-env "https_proxy" "http://127.0.0.1:8888")
          (set-env "NIX_REMOTE" "daemon")
          (set-env "NIX_CONFIG" "experimental-features = nix-command flakes")
          (set-env "SSL_CERT_FILE" "${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt")
          # Without these two, the agent could rename /etc or mount over it to replace the settings.
          # The root becomes read-only only after everything is mounted, so this stays last.
          (unsafe-add-raw-args "--disable-userns")
          (unsafe-add-raw-args "--chdir /work --remount-ro /")
        ]
      );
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
