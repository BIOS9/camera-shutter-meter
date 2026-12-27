{
  description = "Camera shutter meter: tools and checks";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixpkgs-unstable";

  outputs =
    { self, nixpkgs }:
    let
      forEachSystem =
        f:
        nixpkgs.lib.genAttrs [ "x86_64-linux" "aarch64-linux" ] (
          system: f nixpkgs.legacyPackages.${system}
        );
    in
    {
      formatter = forEachSystem (pkgs: pkgs.nixfmt);

      packages = forEachSystem (pkgs: {
        speccheck = pkgs.writeShellApplication {
          name = "speccheck";
          runtimeInputs = [
            pkgs.git
            pkgs.python3
          ];
          text = ''exec python3 ${./tools/speccheck.py} "$@"'';
        };
      });

      checks = forEachSystem (
        pkgs:
        let
          check =
            name: tools: script:
            pkgs.runCommand name { nativeBuildInputs = [ pkgs.git ] ++ tools; } ''
              export HOME=$TMPDIR/home XDG_CACHE_HOME=$TMPDIR/cache OPENSPEC_TELEMETRY=0 NO_COLOR=1
              mkdir -p "$HOME"
              cp -r --no-preserve=mode ${self} source
              cd source
              ${script}
              touch $out
            '';
          python = pkgs.python3.withPackages (p: [ p.pytest ]);
        in
        {
          specs = check "specs" [ pkgs.openspec ] ''
            openspec validate --all --strict --no-interactive
            openspec validate --archived --no-interactive
            openspec lifecycle actions
          '';
          conformance = check "conformance" [ python ] "python3 tools/speccheck.py check";
          tests = check "tests" [
            python
            pkgs.kicad-small
          ] "pytest -p no:cacheprovider";
          boards = check "boards" [
            python
            pkgs.kicad-small
          ] "mkdir -p hardware && python3 tools/boardcheck.py hardware";
          lint =
            check "lint"
              [
                pkgs.actionlint
                pkgs.gitleaks
                pkgs.lychee
                pkgs.nixfmt
                pkgs.reuse
                pkgs.ruff
                pkgs.shellcheck
                pkgs.zizmor
              ]
              ''
                ruff check --no-cache .
                nixfmt --check flake.nix
                actionlint .github/workflows/*.yml
                zizmor --offline .github/workflows
                gitleaks dir --no-banner --redact .
                reuse lint
                export SSL_CERT_FILE=${pkgs.cacert}/etc/ssl/certs/ca-bundle.crt # lychee needs one even offline
                lychee --offline --no-progress README.md CONTRIBUTING.md AGENTS.md docs openspec/specs openspec/explorations
              '';
        }
      );

      devShells = forEachSystem (pkgs: {
        default = pkgs.mkShellNoCC {
          packages = [
            (pkgs.python3.withPackages (p: [ p.pytest ]))
            pkgs.kicad
            pkgs.ngspice
            pkgs.openspec
            pkgs.p7zip
            pkgs.ruff
          ];
          OPENSPEC_TELEMETRY = "0";
        };
      });
    };
}
