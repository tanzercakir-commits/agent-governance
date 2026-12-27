# agent-governance

**A guide for keeping AI-assisted projects organized, with checks that match the risk.**

Projects often outlive a single agent session. agent-governance helps a coding
agent leave a clear record of the plan, the next task, decisions and completed
work. It also defines what needs to be checked before a change is accepted.

Small, reversible changes use the project's normal tests and review process.
Changes with greater consequences receive more scrutiny.

Created by [Tanzer](https://github.com/tanzercakir-commits) · [MIT license](LICENSE)

## Versions

- **Source version: [0.2.0](VERSION).** The v0.2 line adds PRACTICAL and REVIEWED alongside the original STRICT protocol.
- **Published packages:** the [latest GitHub release](https://github.com/tanzercakir-commits/agent-governance/releases/latest) identifies the latest published version and provides source and standalone Skill ZIPs.

This README describes the source in this checkout. `main` may be ahead of the
latest published package. For a released snapshot, use the guide or Skill from
that release and verify the download against its `SHA256SUMS`.

### Checking for new rules before work

In all three profiles the agent checks once per task or resume. The
[local checker](skills/project-governance-bootstrap/scripts/check_governance.py)
compares the project's adopted version and per-section fingerprints with
[GOVERNANCE.json](GOVERNANCE.json) on this repository's `main` branch.
This catches edits between releases. For example, section 1B added the
project map and cleanup rules while the source version stayed at 0.2.0.

After [setup](UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md#1c-check-for-governance-changes-before-work)
the project's agent instructions call this read-only command.

```bash
python3 -I -B .governance/check_governance.py
```

| Result | Next step |
|---|---|
| `MATCH` | Continue with the adopted rules. |
| `REVIEW` | Inspect added, changed and removed sections and report what affects the project. Propose adoption separately. |
| `UNKNOWN` | Explain what could not be checked. Keep local rules in effect. |

The check sends no project data and installs nothing. To compare offline,
pass `--against PATH_TO_SNAPSHOT`. Existing projects need a one-time setup.
Ask the agent to follow section 1C using the project's approved source.
For older releases, `python3 scripts/build_guide.py --snapshot-from PATH_TO_OLD_SOURCE`
prints the baseline from the original guide and VERSION. If their origin
is uncertain, reconcile local rules first.

## What it helps with

- **Continuity:** keep the plan, task queue, progress and decisions in the repository so another session can pick up the work.
- **Clear completion:** agree on what “done” means and check it with the project's actual tests and CI.
- **Appropriate review:** add an independent reviewer when the consequences justify it.
- **Bounded scope:** put useful, unrelated improvements in the backlog instead of expanding the task being finished.
- **Optional working methods:** use a structured workflow when a task benefits from one; browse the [methods catalog](methods/README.md).

## Optional working methods

Governance tells you what must remain true. Methods offer optional ways to do
the work.

| Method | When it helps | Status |
|---|---|---|
| [Low-Level Contract](methods/README.md#low-level-contract-method) | Developing a complex component through small, observable behavior boundaries | Optional |

An owner selects a method for a bounded task in its existing authorized scope or
decision record. Without selection, there are no method requirements. Browse the
[methods catalog](methods/README.md) for the workflow and its limits. A method
does not change the selected governance profile or add a required CI status.

For a top-down walk-through, see the [Car startup example](methods/low-level-contract/examples/car-startup.md):
follow Car's readiness requirement down to Engine's types, outcomes, pseudocode
and test contract, then plan verification back up through the composed system.
The [frame decoder example](methods/low-level-contract/examples/frame-decoder.md)
shows the first four stages for a byte-processing boundary.

## Three levels of checking

| Profile | Typical work | What completion requires |
|---|---|---|
| **PRACTICAL** — the default | Features, fixes and refactors with limited, reversible impact | Focused tests, project CI and the normal review/merge process |
| **REVIEWED** | Changes to shared interfaces or data models with material compatibility or correctness risk | PRACTICAL checks plus a fresh, independent review of the exact change |
| **STRICT** | Governance rules, security, access control, release signing or destructive migrations | The full protocol: independent review, checks tied to the exact commit, authenticated records and controlled acceptance |

Existing stricter project rules always apply. STRICT blocks completion when
required evidence is missing or invalid; its guarantees require the complete
controls to be implemented and tested in the receiving repository.

In PRACTICAL, the owner can change priorities, defer or cancel work with a
recorded reason. An agent cannot silently skip tasks or rewrite their history.
Related small tasks can share a bounded PR when each keeps its own completion
checks and the owner has not required separate PRs.

A review should block work that misses agreed requirements, fails a required
check, introduces material risk within the change, or lacks required evidence.
Other improvements go into the backlog.

## How it fits with other agent tools

There is overlap: planning, tests and independent review are also part of other
engineering skill packs. Their published descriptions emphasize different work:

| Tools | Main focus |
|---|---|
| [Superpowers](https://github.com/obra/superpowers), [Matt Pocock's skills](https://github.com/mattpocock/skills), [Addy Osmani's skills](https://github.com/addyosmani/agent-skills) | Requirements, planning, implementation, testing and review workflows |
| [Karpathy-inspired skills](https://github.com/multica-ai/andrej-karpathy-skills), [Ponytail](https://github.com/DietrichGebert/ponytail) | Clear assumptions, focused changes and avoiding unnecessary code |
| [Anthropic Skills](https://github.com/anthropics/skills), [UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | Specialized tasks such as document creation and interface design |
| [Graphify](https://github.com/Graphify-Labs/graphify) | Exploring relationships across code and documents through a knowledge graph |

**Our strongest fit is a project that needs a durable record of what was agreed,
what was completed and which evidence justified accepting it.** STRICT spells
out how that evidence binds to the reviewed commit and scope, and how failed
attempts remain part of the record. Those controls require project-specific setup.
Other skills can complement this after their rules are reconciled. This is a
design focus, not a measured claim of better speed, cost or code quality.
See the [comparison and sources](docs/COMPARISON.md) for more detail.

## Everyday work in all three profiles

At setup, the agent maps the project's main functions, callers, dependencies
and tests in existing documentation or `docs/PROJECT_MAP.md`. See
[this repository's map](docs/PROJECT_MAP.md) for a worked example.

1. Before editing, check the relevant paths against source and look up earlier
   mistakes in existing notes. Use the map to choose which callers to test.
2. Remove project files the task makes obsolete in the same reviewed change.
   Check ownership, scope, remaining consumers and retention rules first.
   Update references and the map whenever relationships change, then test
   the affected paths.
3. Before handoff, compare the map and the final diff. Limit scratch cleanup to
   disposable files the task created and still owns. Preserve user files,
   deliverables and evidence. Leave uncertain files in place and flag them.

The [guide](UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md#1b-everyday-practices-for-all-profiles)
describes these steps. They require no background monitor or automatic file deletion.

### Codex storage

Project cleanup leaves personal agent storage alone. A repository's `.codex/`
can hold project settings. Your Codex home can hold sessions and worktrees
from multiple projects.

To see which entries use the most space on macOS or Linux, run this read-only
command locally. It lists top-level sizes in KiB, largest first. Keep the
output private.

```sh
find "${CODEX_HOME:-$HOME/.codex}" -mindepth 1 -maxdepth 1 -exec du -sk {} + | sort -nr
```

- For one-off runs you won't resume,
  [`codex exec --ephemeral`](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/exec/src/cli.rs#L88-L90)
  avoids saving session files.
- [`history.max_bytes`](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/core/config.schema.json#L2803-L2811)
  limits only `history.jsonl`. It leaves session files untouched.
- [Archiving](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/thread-store/src/local/archive_thread.rs#L80-L120)
  moves local sessions to `archived_sessions/` under the same home.

If session files account for the space, back up anything you need. If your
CLI lists `delete` in `codex --help`, review `codex delete --help` and use
`codex delete SESSION_ID` only for an inactive session you can discard.
[Deletion is permanent and includes child sessions](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/tui/src/session_archive_commands.rs#L208-L227).
Verify the ID at the prompt. Avoid deleting files or databases by hand.

### CI spending before the first push

A push can start several workflows. Before triggering CI, the agent checks
what will run and which costs the owner has authorized. Free routine checks
stay quiet. When costs are uncertain, the agent gives one short warning in
the working conversation and offers a safer option. It repeats the warning
only if exposure increases or approval expires.

For example, a new private-repository matrix with six macOS jobs and a
20-minute timeout per job can use up to 120 runner-minutes in one run.
The agent can run focused tests locally while the owner confirms the
spending controls and approves the expensive run.

The [CI spending guidance](UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md#1d-check-ci-costs-before-triggering-work)
adds no required status and never changes account settings. The billing owner
controls the actual limit in [GitHub budgets](https://docs.github.com/en/billing/how-tos/set-up-budgets).
An email alert alone leaves spending enabled.

## Safeguards for common agent mistakes

The guide includes practices for the failures seen during development and review:

| Failure pattern | Required practice or control |
|---|---|
| Wrong file or project context | Confirm the repository, branch, commit and real file paths before acting. |
| Command or environment mistakes | Read the actual CI commands and check their prerequisites, inputs and identity. |
| API or GitHub assumptions | Check the pinned interface and intended credential's view; missing fields are not proof of success. |
| Incorrect tests or verification | Use actual contracts and outputs, with both valid and invalid examples. |
| Security or protocol gaps | Check related entry points; STRICT binds acceptance to the exact commit, scope, authorized producer and failure history. |
| Planning or coordination overhead | Choose checks by risk, defer unrelated improvements and reuse still-valid evidence. |
| Weak diagnostics or unsafe publication | Keep sanitized error records; inspect exported files, commit attribution and release metadata. |
| External delays or access limits | Use permitted, bounded readback; an uncertain write is not permission to retry it. |
| Unknown causes | Preserve the observed facts and mark the cause unknown until evidence resolves it. |

Most of these are rules for the agent and reviewer to follow, not automatic
monitoring. Objective controls need implementation and testing in each receiving
project. The incident counts that motivated them do not measure failure rates or
prove fewer mistakes. See the [failure model and evidence limits](docs/FAILURE_MODES.md).

## Get started

1. Open your target project and have its goal and real build/test command ready.
2. Give your coding agent the [single-file guide](UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md).
3. Ask it to prepare the project using this prompt:

```text
Read UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md in full and inspect this project.
Choose the lightest profile that fits the risk: PRACTICAL by default,
REVIEWED for material engineering risk, and STRICT for high-assurance work.
Preserve existing work and stricter project rules. Use our real tests and CI.
Set up the project map and safe cleanup practices in section 1B.
Install the section 1C governance check in this project's agent instructions.
Review CI triggers and spending under section 1D before pushing.
Keep unrelated improvements in the backlog.
Prepare changes on a separate branch and show the results before any
protected merge or settings change.
```

PRACTICAL reuses the project's existing CI and adds only missing records and
working instructions. STRICT also prepares dedicated governance workflows and
protections; installing those controls requires explicit owner authorization.

**Using an Agent Skill:** copy the whole
[`skills/project-governance-bootstrap/`](skills/project-governance-bootstrap/SKILL.md)
folder into your agent's supported skills directory, including `references/`,
`scripts/` and `LICENSE`. Then ask the agent to use `project-governance-bootstrap`.
The single-file guide works without installing a Skill.

An independent reviewer can be another agent or a person. The protocol does not
require a second GitHub account, but existing repository review rules still apply.

## What is included, and what is verified

This repository includes the guide, the portable Skill, executable STRICT
reference contracts, tests and packaging scripts. Copying the guide does not
install an enforcement service: each project must supply its own tests and put
the selected controls into practice.

Repository checks cover the reference code, generated guide consistency and
package contents. They do not establish live enforcement in another project.
Improvements in delivery speed, cost or safety from the new profiles have not
been measured.

The old `agent-governance-lab` and `agent-governance-adoption-lab` GitHub
repositories were deleted. The project does not depend on them to build, test
or package, but their historical live-test records are no longer accessible.
The [validation record](docs/VALIDATION.md) explains what remains verifiable.

## Check or package this repository

Use Python 3.10 or later. These checks need only the standard library:

```bash
python3 scripts/build_guide.py --check
python3 scripts/validate_repo.py
python3 -m unittest discover -s tests -v
python3 scripts/check_mutations.py
python3 scripts/package_release.py --output dist
```

Packaging produces source and standalone Skill ZIPs with SHA-256 checksums in
`dist/`. It prepares local artifacts; publishing a release is a separate step.

## More detail

- [Full guide](UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md) — setup, workflows and the complete STRICT protocol
- [Design](docs/DESIGN.md) and [design choices](docs/COMPARISON.md) — how the approach fits together
- [Threat model](docs/THREAT_MODEL.md) — security assumptions and limits
- [Common failure modes](docs/FAILURE_MODES.md) — recurring mistakes and preventive practices
- [Validation record](docs/VALIDATION.md) and [historical v0.1 checklist](RELEASE_CHECKLIST.md) — checks and evidence availability
- [Contributing](CONTRIBUTING.md) — how to propose and validate changes
