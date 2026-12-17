# Project map

Use this page to find the callers and checks affected by a change. Each
function links to its defining file. Check the current source before editing
and update the affected rows in the same change. Local checks use Python
3.10+ and its standard library.

| Flow and callers | Functions and dependencies | Outputs and focused checks |
|---|---|---|
| Build the guide for readers and the [Skill](../skills/project-governance-bootstrap/SKILL.md) | [`render_guide()`](../scripts/build_guide.py) and the packager use [`render_artifacts()`](../scripts/build_guide.py) to join [numbered parts](../spec/README.md) and embed the contracts and checker. [`snapshot()`](../scripts/build_guide.py) fingerprints the guide and sections using [VERSION](../VERSION). | Check the [guide](../UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md), [snapshot](../GOVERNANCE.json) and [Skill reference](../skills/project-governance-bootstrap/references/UNIVERSAL_PROJECT_GOVERNANCE_GUIDE.md) with `python3 scripts/build_guide.py --check` and [source tests](../tests/test_spec_contract.py). |
| Check before each task or resume in receiving projects | [`read_manifest()`](../skills/project-governance-bootstrap/scripts/check_governance.py) loads the adopted baseline and one public or offline snapshot. [`compare()`](../skills/project-governance-bootstrap/scripts/check_governance.py) checks versions and fingerprints. | Reports MATCH, REVIEW or UNKNOWN without changing files. [Startup tests](../tests/test_governance_check.py) cover older guides, same-version edits, missing input and offline operation. |
| Project an amendment into the queue | [`project_amendment()`](../spec/reference/projection.py) calls [`parse_todo()`](../spec/reference/projection.py) and [`task_id()`](../spec/reference/projection.py) to validate UTF-8 task blocks and IDs. | Returns queue bytes for the protocol's amendment consumers. [Projection tests](../tests/test_projection.py) cover pending, terminal and malformed input. |
| Model publication and validation attempts | [`run_phase()`](../spec/reference/attempts.py) and [`reconciled_success()`](../spec/reference/attempts.py) use [`checked_history()`](../spec/reference/attempts.py). The caller supplies the store, work and publication callbacks. | The model records claims and outcomes. [Attempt tests](../tests/test_attempts.py) use local SQLite and exercise concurrency and ambiguous results. |
| Validate PRs and main pushes in [CI](../.github/workflows/validate.yml) | One Ubuntu job has a five-minute limit. New PR revisions supersede earlier validation for that PR. [Repository checks](../scripts/validate_repo.py) inspect the guide, Skill and workflow pins. [`run()`](../scripts/check_mutations.py) tests seeded defects. | The suite covers [workflow limits](../tests/test_spec_contract.py) and [action inputs](../tests/test_action_inputs.py) against the [pinned fixture](../tests/fixtures/app-token-input-contract.json). CI then packages both archives. |
| Package locally, in CI or during release | [`build()`](../scripts/package_release.py) uses [VERSION](../VERSION), [`public_files()`](../scripts/package_release.py), the guide builder and [`verify_skill()`](../scripts/package_release.py). | Source ZIP, standalone Skill ZIP and `SHA256SUMS`. [Distribution tests](../tests/test_distribution.py) check archive contents and reproducibility. |
| Publish a release | The manual [release workflow](../.github/workflows/release.yml) calls the packager, GitHub CLI and attestation actions within a 15-minute job limit. | Publishes release assets and verifies the tag. [Workflow tests](../tests/test_release_workflow.py) check manual dispatch, timeout and publication safeguards offline. |

## Example change

When adding a public example, follow its links from the README through
`public_files()` to the source archive. A link can work in a checkout and
break in the ZIP. Check the extracted copy before handoff. Keep the standalone
Skill self-contained and put disposable extraction files in a fresh temporary
directory. Preserve existing output directories and any requested packages.
