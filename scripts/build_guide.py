#!/usr/bin/env python3
"""Build standalone guides, including their executable reference contracts."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REFERENCES = (
    "spec/reference/projection.py",
    "spec/reference/attempts.py",
    "skills/project-governance-bootstrap/scripts/check_governance.py",
)
GUIDE = "UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md"
FOOTER = b"\n## Agent Governance snapshot\n\n```json\n"


def snapshot(guide, version):
    """Fingerprint the guide up to its generated footer, including embedded code."""
    body, marker, footer = guide.partition(FOOTER)
    if not body.startswith(b"# Universal Project Governance Bootstrap Guide\n"):
        raise ValueError("unexpected guide header")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[a-z0-9.]+)?", version):
        raise ValueError("invalid governance version")
    sections = {}
    current = None
    fence = None
    for line in body.splitlines(keepends=True):
        if fence:
            if line.rstrip() == fence:
                fence = None
        elif opening := re.match(rb"`{3,}", line):
            fence = opening[0]
        elif heading := re.match(rb"## ([1-9][0-9]*[A-Z]?)\. ", line):
            key = heading[1].decode("ascii")
            if key in sections:
                raise ValueError(f"duplicate guide section {key}")
            current = sections[key] = hashlib.sha256()
        if current is not None:
            current.update(line)
    if fence or not sections:
        raise ValueError("incomplete guide structure")
    data = {
        "schema": "agent-governance/v1",
        "version": version,
        "rules_sha256": hashlib.sha256(body).hexdigest(),
        "sections": {key: digest.hexdigest() for key, digest in sections.items()},
    }
    manifest = (json.dumps(data, indent=2) + "\n").encode("ascii")
    if marker and footer != manifest + b"```\n":
        raise ValueError("guide snapshot does not match its source and version")
    return manifest


def render_artifacts(root=ROOT):
    parts = sorted((root / "spec/parts").glob("[0-9][0-9].md"))
    if not parts:
        raise ValueError("no spec parts found")
    content = b"".join(p.read_bytes() for p in parts)
    for path in REFERENCES:
        name = Path(path).name
        marker = f"<!-- include-reference: {name} -->".encode()
        if content.count(marker) != 1:
            raise ValueError(f"expected one reference include: {name}")
        source = (root / path).read_bytes()
        content = content.replace(marker, b"```python\n" + source + b"```", 1)
    if re.search(br"<!-- include-reference:", content):
        raise ValueError("unknown reference include")
    content.decode("utf-8", errors="strict")
    if b"\r" in content:
        raise ValueError("canonical sources must use LF")
    if FOOTER in content:
        raise ValueError("reserved snapshot footer")
    manifest = snapshot(content, (root / "VERSION").read_text(encoding="ascii").strip())
    return content + FOOTER + manifest + b"```\n", manifest


def render_guide(root=ROOT):
    return render_artifacts(root)[0]


def main():
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--snapshot-from", type=Path, metavar="SOURCE",
                      help="Print the baseline for an existing verified source checkout or ZIP directory")
    args = parser.parse_args()
    if args.snapshot_from:
        source = args.snapshot_from
        version = (source / "VERSION").read_text(encoding="ascii").strip()
        sys.stdout.buffer.write(snapshot((source / GUIDE).read_bytes(), version))
        return 0
    content, manifest = render_artifacts()
    targets = {
        ROOT / GUIDE: content,
        ROOT / "skills/project-governance-bootstrap/references" / GUIDE: content,
        ROOT / "GOVERNANCE.json": manifest,
        ROOT / "skills/project-governance-bootstrap/references/GOVERNANCE.json": manifest,
    }
    if args.check:
        bad = [str(t.relative_to(ROOT)) for t, expected in targets.items()
               if not t.exists() or t.read_bytes() != expected]
        if bad:
            print("generated files out of date: " + ", ".join(bad), file=sys.stderr)
            return 1
        print("generated guide: PASS")
    else:
        for target, expected in targets.items():
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(expected)
        print("generated guide written")
    return 0


if __name__ == "__main__":
    sys.exit(main())
