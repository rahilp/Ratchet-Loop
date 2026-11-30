# Changelog

All notable changes to Ratchet Loop are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Version headings are the `version` field in `.claude-plugin/plugin.json` and `.codex-plugin/plugin.json`. Those two files carry the same version.
A version heading's date is the author date of the commit that set that version.
This repository has no git tags and no GitHub releases.

Git history starts at **1.3.0** (2026-09-29, `3b657e0`). There is no 1.0.0, 1.1.0, or 1.2.0 commit.
The manifests are still **1.14.0** (`b01ba23`, 2026-10-11). Work merged after that bump is listed under [Unreleased](#unreleased).
`main` at `b4eafcf` is that 1.14.0 tree plus the unreleased work below.

Lane letters were reused. The 2026-11 lanes S, D, T, and U are the GitHub pull requests below. Earlier local merges that used the same letters are listed on their own dates.

## [Unreleased]

On `main` after 1.14.0. The manifests were not bumped for this work.

Dates for pull requests [#1](https://github.com/rahilp/Ratchet-Loop/pull/1) through [#6](https://github.com/rahilp/Ratchet-Loop/pull/6) are GitHub `merged_at` in UTC.
Other dates in this section are the author dates on the commits.

### Added

- **Lane U, measured UI gate** ([#6](https://github.com/rahilp/Ratchet-Loop/pull/6), merged 2026-11-28T02:47:46Z, `b4eafcf`). Geometry-then-pixel measure inside the existing UI gate. `ui_measure_mode` is `off`, `report`, or `enforce`. The default in `engine_utils.py` is `report`. Scoped baselines are recorded with `ui-baseline-accept`. The author date on the squash commit is 2026-11-27T21:47:45-05:00. The design spec on `main` still says Task 9 (a green full suite) is pending, and the pull request body at merge still listed that task as remaining.
- **Schedule numbers from the run record** (2026-11-01 to 2026-11-02). Projected finish in `status`, a stall warning when a step stops moving, critical path versus time off it, and a review budget and estimate in `plan-summary`.
- **UI capture fidelity** (2026-11-01 to 2026-11-02). A capture state can set its width. A browser case with no capture warns. Missing cases get marked stubs. The capture is checked before reviewers run. A case that cannot be demonstrated goes back to the capture.
- **OpenCode hooks** (2026-10-31 to 2026-11-02). Installs an OpenCode plugin file. The guard blocks protected edits. Only replies that were typed are recorded. Unfinished work is re-prompted on a best-effort basis. Codex stop and block replies are pinned. The docs describe what OpenCode can and cannot enforce.
- **Apache-2.0 `LICENSE` and `NOTICE`** (2026-11-01, `7b4d81f`).
- **`SECURITY.md` and Codex plugin manifest metadata** (2026-11-01, `61291d2`).
- **Per-role agent, provider, and model settings** (2026-10-29 to 2026-10-30). A global config file sits under the project's. Each config level can be read and written. One line per role names the agents setting. `models` shows the requested model against the model actually used. The outside reviewer's provider and model can be chosen. Sub-agents launch on the chosen model. Orchestrator and director take a start-time model.
- **Context-aware planner** (lane X, merged 2026-10-27, `493692b`). Classifies a checkpoint as greenfield or brownfield and runs a brownfield impact-analysis pass that can only add checks.
- **Several features as one request** (lane I, merged 2026-10-19, `e8c82ec`). Integrate a finished lane, a director policy file, director-signed raise-limit and choice, and start and track several lanes.
- **Done-means lines tied to proof** (lane J, merged 2026-10-19, `82934fc`). Plans link every done-means line. A proven/unproven table is shown. An unproven line blocks the finish. A before/after guard shortcut table is included.
- **Reviewer discovery for OpenCode and Oh My Pi** (lane E, merged 2026-10-12, `981d053`). Paid models are asked about before use.
- **Proof receipt** (lane A, merged 2026-10-11, `6327c0c`). A receipt and time meter at the end of a run. Findings fixed later leave the left-for-later list.
- **CI export** (lane D in the 2026-10-11 merge message, `1d203f9`). `ratchet.py ci-export` writes a GitHub Actions workflow for the project's regression command and saved guardrail checks. The 2026-11 director redesign reused the letter D and is listed above.

### Changed

- **Lane T, test speed** ([#5](https://github.com/rahilp/Ratchet-Loop/pull/5), merged 2026-11-27T20:35:41Z, `e813e8d`). Required test paths stay the same classes of command and the same pass, fail, timeout, and edit-under-test outcomes. `_wait_stretched` wakes on process and watch events when `max_stretch` is at most 1. `tests/run_all.py` uses that event wait. Nested `run_all` is deduped for `test_ui_gate_fidelity_docs`. The pull request records a full suite of 178 passed, 0 failed, in 3512.1s with 2 workers.
- **Lane D, director redesign** ([#4](https://github.com/rahilp/Ratchet-Loop/pull/4), merged 2026-11-27T14:16:20Z, `f0f96ea`). Director versus builder follows the checkout layout (`director_root`). `director-sign` requires `--apply` and tells the caller that pasteable director tokens are no longer used. Enrolled lanes have no claim path. Lane start accepts `--own` and `--depend` so lanes that do not overlap can run together. The pull request records a full suite of 177 passed, 0 failed.
- **Lane S, engine split** ([#3](https://github.com/rahilp/Ratchet-Loop/pull/3), merged 2026-11-26T20:33:00Z, `bc4ea00`). The pull request title calls this a design doc. The merge moves the engine body into `ratchet_engine.py` and leaves `ratchet.py` as a launcher. Paths the engine emits for hooks, the OpenCode plugin, retries, and background spawns name `ratchet.py`. The pull request's test plan left a full `tests/run_all.py` run unchecked.
- **Shorter README** ([#1](https://github.com/rahilp/Ratchet-Loop/pull/1), merged 2026-11-03T00:06:39Z, `05189a7`). The install, gates, and FAQ stay in `README.md`. The longer guide, how-it-works, and command reference moved into `docs/guide.md`, `docs/how-it-works.md`, and `docs/reference.md`.
- **Engine modules** (lane M, merged 2026-10-28, `f0a71f9`). Behavior-preserving split of the then-monolith into `engine_utils`, `fingerprint`, `records`, `provider_discovery`, `run_records`, `plan_support`, and `status_text`. Lane S, above, is the later move of the remaining body into `ratchet_engine.py`.
- **Faster integration tests** (lane R, merged 2026-10-25 `007e418` and 2026-10-28 `b4a76b6`). Speeds up `test_trust_cp5_d` and `test_quota_shared`, then confirms the suite and softens `test_split_check` so additions and re-points are allowed.
- **Faster feedback** (lane H, merged 2026-10-18, `aeb03f1`). Related tests run before the full suite. The suite stops when code changes. Fix rounds use one reviewer. Time limits are load-aware.
- **Quota- and cost-aware reviewer choice** (lane G, merged 2026-10-13, `ef27a4e`). Large reviews can run on OpenCode.
- **Fewer questions and waits on multi-lane runs** (lane F, merged 2026-10-12, `fa00e38`).
- **A quick path for small changes, including docs-only steps** (lane B, merged 2026-10-12, `a31e77c`).
- **In-process engine calls in the test suite** (2026-10-28, `1f65f9f`).
- **Load-aware full suite** (lane V, merged 2026-10-23, `050e6c8`). Stabilizes load-flaky integration suites and makes `run_all` load-aware.
- **Provider-config fast follow** (2026-10-31 to 2026-11-01). Repair wording names the full id. Role rows name the real default. A models view agrees with the reviewer pick. A chosen model's passed test is remembered. An old copied project setting stops hiding a machine-wide one.

### Fixed

- **Doctor plugin check, without a second Claude hooks registration.** Claude Code loads `hooks/hooks.json` by default and merges a manifest `hooks` path with that file, so `.claude-plugin/plugin.json` does not set `hooks`. Stop, UserPromptSubmit, and PreToolUse stay in `hooks/hooks.json`. `doctor` reports a Claude Code or Codex plugin directory only when it can see one enabled on disk, and it warns when that directory and an `install-hooks` config are both present. It does not treat the repo's own `hooks/hooks.json` as proof the plugin is loaded. Codex's manifest is unchanged. Copilot is unchanged. No marketplace file was added.
- **Doc checks after the README move** ([#2](https://github.com/rahilp/Ratchet-Loop/pull/2), merged 2026-11-03T00:34:51Z, `696103c`). `test_split_check` reads the test list from the combined docs. Follow-ups on 2026-11-05 (`cef775a`) and 2026-11-06 (`3d24044`) normalize a wall-clock probe timestamp and point doc-content checks at those combined docs.
- **Hook crash on non-object JSON stdin** (2026-10-28, `618da84`). Codex `list` no longer calls `.get()` on a non-object.
- **Three review-round deadlocks** (2026-10-23 to 2026-10-25). Scoped review shows real changes first. A reviewer pin change reopens the round. A carried fix-round pick respects a fresh pin. `approve-changes` stamps the prior pin, not the resolved reviewers.
- **Test runs leaking run context to child processes** (2026-10-25, `d4ed21d`). `_run_cmd` strips the run environment.
- **A refused adversarial round dropping the fix** (2026-10-22, `f3d8934`). The fix stays visible.
- **Huge diffs in adversarial rounds** (2026-10-22, `0f7a8b0` and `320a144`). Fix rounds summarize huge deleted files. Full rounds summarize deletes and deprioritize huge adds.
- **Wrong provider fields** (2026-10-31, `a46782f`). A bad provider field is refused and the command returns instead of crashing.

### Security

- **The guard lets read-only commands through and refuses shell writes into run files** (lane C, merged 2026-10-12, `fed2944`).
- **Wrong provider fields are refused** (2026-10-31, `a46782f`). A bad provider field returns a refusal and does not crash.

## [1.14.0] - 2026-10-11

`b01ba23`

### Added

- Plans build on what earlier work learned.

## [1.13.0] - 2026-10-11

`90e2ba8`

### Changed

- Reviews stay bounded, and every agent stays on the objective.

## [1.12.0] - 2026-10-10

`98def08`

### Added

- The objective stays on the plan, and reviews converge.

## [1.11.0] - 2026-10-09

`d679ba9`

### Changed

- Faster, self-cleaning test suite. Agents can wait on background work.

## [1.10.0] - 2026-10-06

`f2fb832`

### Fixed

- Trust holes closed: hook errors are visible, the per-CLI table matches what each CLI enforces, reviews live in the round folder, agent-set overrides are refused, approvals are tied to the question that was asked, per-test results are recorded, and reviews are signed.

## [1.9.1] - 2026-10-03

`74ba320`

### Fixed

- The viewer starts on machines with slow reverse DNS. Tests are isolated from the host.

## [1.9.0] - 2026-10-03

`bc8ebef`

### Added

- When a project has no spec tool, Ratchet offers a running spec.

## [1.8.0] - 2026-10-03

`c8f850c`

### Added

- Build from OpenSpec, GitHub Spec Kit, and BMAD specs.

## [1.7.0] - 2026-10-03

`1fe9557`

### Added

- Guardrail checks are proven on real past code. High-risk kinds get disguised variants. A check that missed a case is strengthened.

## [1.6.0] - 2026-10-03

`5ffbec5`

### Added

- A repeated finding can become an automatic check (a guardrail).

## [1.5.0] - 2026-10-02

`5875ce5`, with same-day fixes in `680c6e2` (version field left at 1.5.0)

### Added

- Reviewers from another company go first. Roles have models. Findings have a severity bar. Review rounds are scoped to the change.

### Fixed

- Carried-over findings stay in scope. Finding paths are matched more strictly. Custom-command providers and model maps are locked at approval. Company aliases are recognized. An in-progress run is not stopped by this update. Model-name matching is stricter.

## [1.4.3] - 2026-09-29

`72e9bb8`

### Added

- A lettered choice can carry an approval.

## [1.4.2] - 2026-09-29

`8cb0286`

### Fixed

- UI-gate smoke run fixes.

## [1.4.1] - 2026-09-29

`3497675`

### Fixed

- Yes detection is strict. One question has one answer. Hook status is enforcing. A commit contains only the reviewed changes.

## [1.4.0] - 2026-09-29

`5352ada`

### Fixed

- Dogfood triage: a lock against weakening tests, a director ask, log dedupe, and planner UI guidance.

## [1.3.0] - 2026-09-29

`3b657e0`

### Added

- First commit on this repository. Plugin manifests set to 1.3.0. The README in that commit describes one orchestrator skill that splits a feature into checkpoints. Each checkpoint has to pass four gates before the next starts: behavior tests written before the code, a UI review against the prototype, an adversarial review, and a human review.
