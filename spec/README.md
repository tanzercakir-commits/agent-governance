# Specification source

The maintainable source of the universal governance guide lives in `spec/parts/`.

The builder concatenates the numbered files in lexical order, expands the
two contracts in `spec/reference/` and embeds the
[task-start checker](../skills/project-governance-bootstrap/scripts/check_governance.py).

```bash
python3 scripts/build_guide.py
```

That command generates two identical guide copies and two identical snapshots.

- `UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md`
- `skills/project-governance-bootstrap/references/UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md`
- `GOVERNANCE.json`
- `skills/project-governance-bootstrap/references/GOVERNANCE.json`

The snapshot contains the source VERSION and SHA-256 digests of the rendered
guide before its generated JSON footer and of each numbered section. Each
section starts at its heading and ends just before the next numbered heading
or the end of the guide body. Headings inside fenced examples are ignored.
The footer lets a single-file user recover the exact same baseline.

Run `python3 scripts/build_guide.py --check` to check all four generated files.
Never edit them by hand. The checker compares the guide, including embedded
code. Changes only to README, optional methods or Skill wording are outside
the rule comparison.

`projection.py` defines normative byte framing. `attempts.py` is an executable
protocol model over a trusted create-only store; it is not an installed GitHub
adapter. Both are embedded in the single-file distribution. Run
`python3 -m unittest discover -s tests -v` after changing either contract.

The split source exists only for maintainability. Users of the project should normally consume the single root guide or the bundled Agent Skill.
