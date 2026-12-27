import subprocess
import sys

import pytest
import speccheck

SPEC = """# Lamp

## Purpose
Lights the bench.

## Requirements

### Requirement: LAMP-001 Brightness
The lamp SHALL be bright.

#### Scenario: On
- **WHEN** it is on
- **THEN** it is bright
"""
COVER = """[requirements.LAMP-001]
status = "verified"
implementation = ["tools/lamp.py"]
evidence = ["tests/test_lamp.py::test_bright"]
"""


@pytest.fixture
def repo(tmp_path):
    for name, text in {"openspec/specs/lamp/spec.md": SPEC, "verification/coverage.toml": COVER,
                       "tools/lamp.py": "LUMENS = 800\n", "docs/index.md": "# Lamp\n",
                       "tests/test_lamp.py": "def test_bright():\n    pass\n"}.items():
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    speccheck.accept(tmp_path, ["LAMP-001"])
    assert speccheck.check(tmp_path) == []
    return tmp_path


def edit(path, old, new):
    text = path.read_text()
    assert old in text
    path.write_text(text.replace(old, new))


@pytest.mark.parametrize("path, old, new, part", [
    ("openspec/specs/lamp/spec.md", "be bright", "be dim", "requirement"),
    ("tools/lamp.py", "800", "8", "implementation"),
    ("tests/test_lamp.py", "pass", "return", "evidence"),
])
def test_change_on_one_side_fails(repo, path, old, new, part):
    edit(repo / path, old, new)
    assert speccheck.check(repo) == [f"LAMP-001: {part} changed since the last comparison"]
    speccheck.accept(repo, ["LAMP-001"])
    assert speccheck.check(repo) == []


def test_file_without_requirement_fails(repo):
    (repo / "tools/extra.py").write_text("")
    assert speccheck.check(repo) == ["tools/extra.py: implements no requirement"]


def test_requirement_without_entry_fails(repo):
    edit(repo / "verification/coverage.toml", "LAMP-001", "LAMP-002")
    assert "LAMP-001: in a spec but not in coverage.toml" in speccheck.check(repo)
    assert "LAMP-002: in coverage.toml but not in any spec" in speccheck.check(repo)


def test_missing_test_fails(repo):
    edit(repo / "tests/test_lamp.py", "test_bright", "test_other")
    assert speccheck.check(repo) == ["LAMP-001: no such test: tests/test_lamp.py::test_bright"]


def test_verified_needs_evidence(repo):
    edit(repo / "verification/coverage.toml", '"tests/test_lamp.py::test_bright"', "")
    assert speccheck.check(repo) == ["LAMP-001: verified, but names no evidence"]


@pytest.mark.parametrize("name", ["docs/index.md", "README.md"])
def test_time_bound_wording_fails(repo, name):
    (repo / name).write_text("Dimming is planned.\n")
    assert speccheck.check(repo) == [f"{name}:1: time-bound wording: 'planned'"]


def test_time_bound_wording_in_spec_fails(repo):
    edit(repo / "openspec/specs/lamp/spec.md", "Lights", "Previously lit")
    assert speccheck.check(repo) == ["openspec/specs/lamp/spec.md:4: time-bound wording: 'Previously'"]


def test_finished_change_must_be_archived(repo):
    tasks = repo / "openspec/changes/add-lamp/tasks.md"
    tasks.parent.mkdir(parents=True)
    tasks.write_text("- [x] 1.1 Fit bulb\n- [ ] 1.2 Test bulb\n")
    assert speccheck.check(repo) == []
    tasks.write_text("- [x] 1.1 Fit bulb\n- [x] 1.2 Test bulb\n")
    assert speccheck.check(repo) == ["openspec/changes/add-lamp: finished, but not archived"]


def test_pr_needs_archived_change():
    assert speccheck.pr_errors({"docs/index.md": "M", "flake.lock": "M"}) == []
    assert speccheck.pr_errors({"tools/lamp.py": "M"}) == [
        "tools/lamp.py: changed without an archived OpenSpec change"]
    assert speccheck.pr_errors({"openspec/specs/lamp/spec.md": "M"}) != []
    folder = "openspec/changes/archive/2026-01-01-add-lamp"
    proposal, report = f"{folder}/proposal.md", f"{folder}/verification.md"
    assert speccheck.pr_errors({"tools/lamp.py": "M", proposal: "A", report: "A"}) == []
    assert speccheck.pr_errors({"tools/lamp.py": "M", proposal: "M", report: "M"}) != []
    assert speccheck.pr_errors({"tools/lamp.py": "M", proposal: "A"}) == [
        "2026-01-01-add-lamp: archived without a verification.md"]


def test_release_needs_every_requirement_verified(repo):
    def release():
        return subprocess.run([sys.executable, speccheck.__file__, "--root", repo, "release"],
                              capture_output=True, text=True)
    assert release().returncode == 0
    edit(repo / "verification/coverage.toml", '"verified"', '"implemented"')
    assert speccheck.check(repo) == []
    assert "LAMP-001: implemented" in release().stderr


def test_requirement_ids_are_unique(repo):
    spec = repo / "openspec/specs/lamp/spec.md"
    spec.write_text(SPEC + "\n### Requirement: LAMP-001 Colour\n\n### Requirement: Size\n")
    errors = speccheck.check(repo)
    assert "openspec/specs/lamp/spec.md: duplicate requirement ID LAMP-001" in errors
    assert "openspec/specs/lamp/spec.md: requirement without an ID: 'Size'" in errors


def test_missing_files_fail(repo):
    (repo / "tools/lamp.py").unlink()
    (repo / "tests/test_lamp.py").unlink()
    assert speccheck.check(repo) == ["LAMP-001: no such evidence: tests/test_lamp.py",
                                     "LAMP-001: no such implementation: tools/lamp.py"]


def test_pr_reads_git(repo):
    def git(*args):
        subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", *args],
                       cwd=repo, check=True, capture_output=True)

    def pr():
        return subprocess.run([sys.executable, speccheck.__file__, "--root", repo, "pr", "base"],
                              capture_output=True, text=True)
    git("init", "-q")
    git("add", ".")
    git("commit", "-qm", "base")
    git("tag", "base")
    edit(repo / "tools/lamp.py", "800", "900")
    git("commit", "-qam", "brighter")
    assert "tools/lamp.py: changed without an archived OpenSpec change" in pr().stderr
    folder = repo / "openspec/changes/archive/2026-01-01-brighter"
    folder.mkdir(parents=True)
    (folder / "proposal.md").write_text("# Brighter\n")
    (folder / "verification.md").write_text("# Verification\n")
    git("add", ".")
    git("commit", "-qm", "record")
    assert pr().returncode == 0


def test_ignored_files_do_not_count(repo):
    edit(repo / "verification/coverage.toml", "tools/lamp.py", "tools")
    (repo / ".gitignore").write_text("*.tmp\n")
    subprocess.run(["git", "init", "-q"], cwd=repo, check=True)
    speccheck.accept(repo, ["LAMP-001"])
    (repo / "tools/state.tmp").write_text("x")
    assert speccheck.check(repo) == []
    (repo / "tools/state.py").write_text("x")
    assert speccheck.check(repo) == ["LAMP-001: implementation changed since the last comparison"]
