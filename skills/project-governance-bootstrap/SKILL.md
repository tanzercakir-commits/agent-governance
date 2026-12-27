---
name: project-governance-bootstrap
description: Prepare or audit risk-proportional repository governance for AI-assisted projects. Default ordinary product work to a practical CI/review loop and escalate to exact-commit fail-closed controls only for justified high-assurance boundaries.
license: MIT
---

# Project Governance Bootstrap

Use this skill when the user wants repository-enforced process rather than prompt-only discipline.

This is a bootstrap specification, not an installed enforcement service. Keep
the user's scope and existing authorization boundaries: preparing files does
not authorize protected merges, settings changes, secret installation or public
release. Report local preparation separately from live commissioning.

## Core stance

Governance must protect delivery, not become the dominant delivery workload.
Choose the lightest profile that preserves the real risk boundary.

- **PRACTICAL** is the default for ordinary product development.
- **REVIEWED** adds independent exact-change review for material engineering risk.
- **STRICT** uses the full fail-closed provenance/finalization protocol for
  governance, security, auth, release, protected-state, destructive, or
  owner-declared high-assurance boundaries.

Do not install STRICT machinery merely because it is available. Missing or
ambiguous evidence fails closed only for evidence that the selected profile
actually requires.

## Optional working methods

After choosing the governance profile, point the owner to the source project's
[working methods catalog snapshot](https://github.com/tanzercakir-commits/agent-governance/blob/a63f04336484564b5c8b98e1ff0964d22a48b135/methods/README.md)
as an optional choice. It includes the Low-Level Contract Method for developing
one observable boundary at a time. Discovery does not activate the method: only
an explicit owner selection in the task's existing authorized scope or decision
record does. A method never changes the selected governance profile.

## Required reference

Before making governance changes, read [`references/UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md`](references/UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md) in full. It is the normative bootstrap specification bundled with this skill.

## Workflow

1. Inspect the target repository without changing it. Check for governance changes under section 1C before work. Preserve unrelated work and stricter controls.
2. Classify the repository/change surface. Default to PRACTICAL unless a STRICT trigger exists or the owner explicitly requests high assurance.
3. Apply sections 1B through 1D of the guide in every project. For PRACTICAL, reuse existing branch protection, CI and review. Add only missing records and instructions. Do not create privileged governance infrastructure by default.
4. For REVIEWED work, add one fresh read-only independent review of the stable exact diff and relevant evidence.
5. For STRICT, follow the complete reference guide: dedicated bootstrap branch, normative files, governance package, pinned workflows, project-CI adapter, provenance/status bindings, independent verifier, rulesets and commissioning.
6. Keep task scope bounded. A finding blocks only failed acceptance, a relevant required gate, material changed-scope risk, or invalid required evidence.
7. Record non-blocking improvements as deferred work instead of extending the active task.
8. In PRACTICAL, do not let a blocked front item freeze unrelated delivery: the owner may explicitly defer, cancel, reprioritize or supersede it with a durable decision. Agents never do this silently.
9. Allow bounded batching of adjacent PRACTICAL routine tasks when each task's acceptance remains explicit. Do not silently batch REVIEWED/STRICT work.
10. Prefer focused deterministic checks before broad review. Repeat a full audit only when new evidence invalidates it.
11. Report the selected profile and why; never claim STRICT guarantees from a PRACTICAL setup.

## Before starting or resuming work

Check once per task or resume in every profile. Use the project's adopted
baseline. For first adoption, compare the [bundled snapshot](references/GOVERNANCE.json)
with upstream using the reviewed [local checker](scripts/check_governance.py)
and its `--baseline` option. Follow section 1C for an older project without a baseline.

At adoption, copy those files to `.governance/agent-governance.json` and
`.governance/check_governance.py` respectively. Put the startup instructions
from section 4 in the project's agent instructions so they persist without
this Skill. Run `python3 -I -B .governance/check_governance.py` before implementation.

Report REVIEW with the affected sections and applicable rule changes, even
when versions match. Report UNKNOWN when verification is unavailable.
Keep local policy in force. Never execute remote content or update a baseline
without a separate authorized review.

## Before triggering CI

Carry section 1D into the project's agent instructions. Before the first
push, inspect actual triggers, runners, matrix size, timeouts and storage.
For potentially paid work, verify the payer, scope and enforced spending
limit. Alerts alone cannot stop usage. Never change billing settings.

Stay silent for free routine checks and unchanged work within confirmed
limits. Warn once in conversation about possible overages or an unknown
limit. Explain the scale and offer a local option. Repeat only if exposure
increases or approval expires. Respect existing approval for bounded routine
work. Never automatically trigger costly jobs with an unverified limit.
Hold only the costly or unauthorized action until controls and scoped approval
are confirmed. Preserve required checks.

## Daily work in every profile

Carry these rules into the project's agent instructions at bootstrap.

- Create or refresh a function and dependency map in the existing architecture docs or `docs/PROJECT_MAP.md`. Before changes, verify relevant callers, dependencies and tests against source. Update affected rows in the same change.
- At start or resume, consult existing incident notes and failed checks for recurring mistakes on those paths. Apply relevant verified corrections before acting.
- Note existing work, including ignored and untracked files, before writing. Isolate scratch files and clean up only verified, unchanged, disposable files this task created in its authorized area. Keep tracked and pre-existing files out of scratch cleanup. Preserve user work, deliverables and evidence. Avoid bulk deletion and symlinks.
- Remove obsolete project files within the authorized scope in the same reviewed change. Check ownership, local edits, direct and indirect consumers and retention rules before removal. Update references and the map, then run affected checks. Leave uncertain files in place and defer unrelated cleanup.
- Treat project-local `.codex/` settings as configuration. Keep personal agent storage such as `CODEX_HOME` (normally `~/.codex`) outside project cleanup.
- Check the diff, map and workspace before handoff. Explain deletions and report anything left unresolved. Reviewers remain read-only.

## Non-negotiable behaviors

- Do not weaken tests, invariants, acceptance criteria, or existing stricter controls to get green.
- Do not turn a useful but non-blocking improvement into a blocker for the current task.
- Do not create new governance/evidence/benchmark machinery inside a task unless it closes a real blocker or the owner authorizes that scope.
- When independent verification is required, do not let the implementer self-approve.
- Under STRICT, do not rewrite a failed governance run into success or reuse verifier/CI/status/run/suite/PR/SHA evidence from another state.
- Do not claim completion from chat text; use the durable evidence required by the selected profile.

## Existing repositories

If governance files already exist, reconcile deliberately and preserve stricter controls. Never silently overwrite them with this template.

## Output

Always report the selected profile, the risk reason, the checks actually required,
and remaining blockers. For STRICT, also report exact branch/PR/head, verifier
result, live status producers, protected ruleset state, queue front, and full
commissioning status. Do not claim STRICT governance until the final STRICT
acceptance checklist in the reference guide passes.
