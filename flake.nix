{
  description = "Camera shutter meter: tools and checks";

  inputs.nixpkgs.url = "https://channels.nixos.org/nixpkgs-unstable/nixexprs.tar.zst";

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
          runtimeInputs = [ pkgs.git ];
          text = ''exec ${pkgs.lib.getExe pkgs.python3} ${./tools/speccheck.py} "$@"'';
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
          conformance = check "conformance" [
            self.packages.${pkgs.stdenv.hostPlatform.system}.speccheck
          ] "speccheck check";
          tests = check "tests" [ python ] "pytest -p no:cacheprovider";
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
            pkgs.gh
            pkgs.git
            pkgs.kicad
            pkgs.libfaketime
            pkgs.ngspice
            pkgs.nixfmt
            pkgs.openspec
            pkgs.p7zip
            pkgs.ruff
          ];
          OPENSPEC_TELEMETRY = "0";
        };
      });
    };
}
