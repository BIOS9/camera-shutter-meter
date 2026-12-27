import subprocess
import sys
from pathlib import Path

import boardcheck
import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.mark.parametrize("name, expected", [
    ("clean.kicad_pcb", []), ("crossing.kicad_pcb", ["tracks_crossing"]),
    ("unrouted.kicad_pcb", ["unconnected_items"]), ("dangling/dangling.kicad_sch", ["label_dangling"])])
def test_reports_the_fault(name, expected):
    assert boardcheck.violations(FIXTURES / name) == expected


def test_compares_board_with_schematic():
    assert "extra_footprint" in boardcheck.violations(FIXTURES / "mismatch/mismatch.kicad_pcb")


def test_finds_boards_and_top_sheets(tmp_path):
    for name in ("a/a.kicad_pcb", "a/a.kicad_pro", "a/a.kicad_sch", "a/sub.kicad_sch"):
        (tmp_path / name).parent.mkdir(exist_ok=True)
        (tmp_path / name).touch()
    assert [p.name for p in boardcheck.sources(tmp_path)] == ["a.kicad_pcb", "a.kicad_sch"]


def test_unreadable_board_is_an_error(tmp_path):
    bad = tmp_path / "bad.kicad_pcb"
    bad.write_text("not a board")
    with pytest.raises(RuntimeError, match="bad.kicad_pcb"):
        boardcheck.violations(bad)


def test_exit_status(tmp_path):
    def run(folder):
        return subprocess.run([sys.executable, boardcheck.__file__, folder]).returncode
    assert run(FIXTURES) == 1
    (tmp_path / "clean.kicad_pcb").write_text((FIXTURES / "clean.kicad_pcb").read_text())
    assert run(tmp_path) == 0
