#!/usr/bin/env python3
"""Run KiCad's rule checks on every board and schematic under a directory.

  tools/boardcheck.py hardware

Any violation fails, warnings included. A violation excluded inside KiCad also
fails: an exception belongs in the project's rule severities, where it is reviewed.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path


def violations(source):
    """Return the violation types KiCad reports for a .kicad_pcb or .kicad_sch file."""
    board = source.suffix == ".kicad_pcb"
    cmd = ["kicad-cli", *(["pcb", "drc"] if board else ["sch", "erc"]), "--severity-all", "--format", "json"]
    if board and source.with_suffix(".kicad_sch").exists():
        cmd.append("--schematic-parity")
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "report.json"
        run = subprocess.run([*cmd, "-o", str(out), str(source)], capture_output=True, text=True)
        if run.returncode or not out.exists():
            raise RuntimeError(f"{source}: kicad-cli failed: {run.stderr or run.stdout}")
        report = json.loads(out.read_text())
    groups = [report] if board else report["sheets"]
    return sorted(v["type"] for g in groups
                  for part in ("violations", "unconnected_items", "schematic_parity") for v in g.get(part, []))


def sources(root):
    """Boards, and the top sheet of each project (KiCad follows sub-sheets itself)."""
    return sorted([*root.rglob("*.kicad_pcb"),
                   *(p for p in root.rglob("*.kicad_sch") if p.with_suffix(".kicad_pro").exists())])


def main():
    failed = False
    found = sources(Path(sys.argv[1]))
    for source in found:
        kinds = violations(source)
        failed |= bool(kinds)
        print(f"{source}: {', '.join(kinds) or 'clean'}")
    print(f"{len(found)} files checked")
    sys.exit(failed)


if __name__ == "__main__":
    main()
