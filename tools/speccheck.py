#!/usr/bin/env python3
"""Check that specs, implementation and evidence agree.

  tools/speccheck.py check          every rule that needs only the working tree
  tools/speccheck.py pr BASE        rules about what changed since a git revision
  tools/speccheck.py accept ID...   record that a requirement was compared with its files
  tools/speccheck.py release        fail unless every requirement is verified

verification/coverage.toml names the files that implement each requirement and
the evidence for it. verification/coverage.lock holds fingerprints of the
requirement text and of those files, taken when they were last compared. A
fingerprint that differs means one side changed without the other being checked.
Statuses are "implemented" (built, evidence incomplete) and "verified".
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

IMPLEMENTATION = ("hardware", "firmware", "host", "tools")
STATUSES = ("implemented", "verified")
PRESENT_TENSE = ("openspec/specs", "docs", "README.md", "CONTRIBUTING.md")
SKIP = {"__pycache__", ".cache"}
HEADING = re.compile(r"^### Requirement: (.+)$", re.M)
ID = re.compile(r"[A-Z]+-\d{3}\b")
# Wording that ties a present-tense document to a moment in time.
TIMEBOUND = re.compile(r"\b(previously|formerly|no longer|currently|TBD|TODO|planned|coming soon"
                       r"|in (the )?future)\b", re.I)


def files_under(path):
    """Files at or below path, without those git ignores when path is in a repository."""
    if path.is_file():
        return [path]
    if not path.is_dir():
        return []
    git = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         cwd=path, capture_output=True, text=True)
    if git.returncode == 0:
        return sorted(p for name in set(git.stdout.split("\0")) if name and (p := path / name).is_file())
    return sorted(p for p in path.rglob("*") if p.is_file() and not SKIP & set(p.parts))


def digest(chunks):
    h = hashlib.sha256()
    for c in chunks:
        h.update(len(c).to_bytes(8, "big") + c)
    return h.hexdigest()[:16]


def requirements(root):
    """Return ({id: requirement text}, errors) for all main specs."""
    found, errors = {}, []
    for spec in sorted((root / "openspec/specs").rglob("spec.md")):
        text, name = spec.read_text(), spec.relative_to(root)
        heads = list(HEADING.finditer(text))
        for i, m in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(text)
            key = ID.match(m[1])
            if not key:
                errors.append(f"{name}: requirement without an ID: {m[1]!r}")
            elif key[0] in found:
                errors.append(f"{name}: duplicate requirement ID {key[0]}")
            else:
                body = text[m.start():end]
                found[key[0]] = "\n".join(line.rstrip() for line in body.strip().splitlines())
    return found, errors


def load(root):
    cover = tomllib.loads((root / "verification/coverage.toml").read_text())
    lock = root / "verification/coverage.lock"
    return cover, json.loads(lock.read_text()) if lock.exists() else {}


def fingerprint(root, text, entry):
    def tree(names):
        paths = [p for n in names for p in files_under(root / n)]
        return digest(x for p in paths for x in (str(p.relative_to(root)).encode(), p.read_bytes()))
    return {"requirement": digest([text.encode()]),
            "implementation": tree(entry.get("implementation", [])),
            "evidence": tree(sorted({e.split("::")[0] for e in entry.get("evidence", [])}))}


def entry_errors(root, key, entry):
    status = entry.get("status")
    if status not in STATUSES:
        return [f"{key}: status must be one of {', '.join(STATUSES)}"]
    impl, evidence = entry.get("implementation", []), entry.get("evidence", [])
    errors = []
    if not impl:
        errors.append(f"{key}: names no implementation")
    if status == "verified" and not evidence:
        errors.append(f"{key}: verified, but names no evidence")
    for name in impl:
        if not files_under(root / name):
            errors.append(f"{key}: no such implementation: {name}")
    for name in evidence:
        path, _, test = name.partition("::")
        if not (root / path).exists():
            errors.append(f"{key}: no such evidence: {path}")
        elif test and not re.search(rf"^def {re.escape(test)}\(", (root / path).read_text(), re.M):
            errors.append(f"{key}: no such test: {name}")
    return errors


def check(root):
    reqs, errors = requirements(root)
    cover, lock = load(root)
    entries, unowned = cover.get("requirements", {}), cover.get("unowned", {})
    errors += [f"{k}: in a spec but not in coverage.toml" for k in reqs.keys() - entries.keys()]
    errors += [f"{k}: in coverage.toml but not in any spec" for k in entries.keys() - reqs.keys()]
    errors += [f"{k}: in coverage.lock but not in coverage.toml" for k in lock.keys() - entries.keys()]
    owned = set()
    for key in sorted(entries.keys() & reqs.keys()):
        entry = entries[key]
        bad = entry_errors(root, key, entry)
        errors += bad
        for name in entry.get("implementation", []):
            owned.update(files_under(root / name))
        if bad:
            continue
        now, then = fingerprint(root, reqs[key], entry), lock.get(key)
        if then is None:
            errors.append(f"{key}: never compared with its files")
        elif changed := [part for part in now if now[part] != then.get(part)]:
            errors.append(f"{key}: {' and '.join(changed)} changed since the last comparison")
    for name in unowned:
        if not files_under(root / name):
            errors.append(f"unowned: no such file: {name}")
        owned.update(files_under(root / name))
    for top in IMPLEMENTATION:
        errors += [f"{p.relative_to(root)}: implements no requirement"
                   for p in files_under(root / top) if p not in owned]
    for name in PRESENT_TENSE:
        for doc in (p for p in files_under(root / name) if p.suffix == ".md"):
            for n, line in enumerate(doc.read_text().splitlines(), 1):
                if m := TIMEBOUND.search(line):
                    errors.append(f"{doc.relative_to(root)}:{n}: time-bound wording: {m[0]!r}")
    for tasks in sorted((root / "openspec/changes").glob("*/tasks.md")):
        boxes = re.findall(r"^\s*- \[(.?)\]", tasks.read_text(), re.M)
        if boxes and all(b in "xX" and b for b in boxes):
            errors.append(f"{tasks.parent.relative_to(root)}: finished, but not archived")
    return sorted(errors)


def pr_errors(changed):
    """changed: {path: git status letter} between the base and the proposed tree."""
    archived = {m[1] for p, s in changed.items()
                if s == "A" and (m := re.match(r"openspec/changes/archive/([^/]+)/proposal\.md$", p))}
    if archived:
        return sorted(f"{name}: archived without a verification.md" for name in archived
                      if changed.get(f"openspec/changes/archive/{name}/verification.md") != "A")
    return sorted(f"{p}: changed without an archived OpenSpec change" for p in changed
                  if p.startswith("openspec/specs/") or p.split("/")[0] in IMPLEMENTATION)


def git_changes(root, base):
    out = subprocess.run(["git", "diff", "--name-status", "--no-renames", "-z", f"{base}...HEAD"],
                         cwd=root, check=True, capture_output=True, text=True).stdout.split("\0")
    return dict(zip(out[1::2], out[0::2]))


def accept(root, keys):
    reqs, _ = requirements(root)
    cover, lock = load(root)
    for key in keys:
        entry = cover["requirements"].get(key)
        if key not in reqs or not entry:
            sys.exit(f"{key}: needs both a spec and an entry in coverage.toml")
        if bad := entry_errors(root, key, entry):
            sys.exit("\n".join(bad))
        lock[key] = fingerprint(root, reqs[key], entry)
    lock = {k: v for k, v in lock.items() if k in reqs}
    (root / "verification/coverage.lock").write_text(json.dumps(lock, indent=2, sort_keys=True) + "\n")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", type=Path, default=Path.cwd())
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("check")
    sub.add_parser("release")
    sub.add_parser("pr").add_argument("base")
    sub.add_parser("accept").add_argument("ids", nargs="+")
    a = p.parse_args()
    root = a.root.resolve()
    if a.cmd == "accept":
        return accept(root, a.ids)
    errors = pr_errors(git_changes(root, a.base)) if a.cmd == "pr" else check(root)
    if a.cmd == "release":
        errors += [f"{k}: {e.get('status')}" for k, e in load(root)[0]["requirements"].items()
                   if e.get("status") != "verified"]
    if errors:
        sys.exit("\n".join(errors))
    if a.cmd != "pr":
        states = [e["status"] for e in load(root)[0]["requirements"].values()]
        print(", ".join(f"{states.count(s)} {s}" for s in STATUSES))


if __name__ == "__main__":
    main()
