# q-painleve-lean downstream branch

`downstream` is upstream `TauCetiProject/TauCetiWorker` `main` plus the changes below, used by the
`q-painleve-lean/QPainleve` workers (`~/.config/qpainleve/workers.toml`). `main` of this fork mirrors
upstream and carries nothing of its own.

Each change is one commit with a test. Remove a change once upstream carries the same behaviour.

| Change | Why | Files | Remove when |
| --- | --- | --- | --- |
| Allow continued QPainleve fixes | With `QPAINLEVE_UNLIMITED_FIX_ROUNDS=1`, keep fixing new heads after six unapproved rounds. Per-head retries stay capped. | `tauceti_worker/work_units.py`, `tests/global_maintenance.py` | upstream provides a per-worker switch for the fix-round cap |
| Restore the QPainleve root cache | Set `QPAINLEVE_R2_READ=1` on fix hosts only after validating publication. Leave the external CI service off. After mandatory dependency restoration, one bounded anonymous Lake fetch reuses local archives. Unset the flag for rollback. | `tauceti_worker/agents.py`, `tests/dependency_cache_round.py` | upstream supports a separate optional worker reader |
| Spend Codex credits above a floor once a window is spent | The pacer reads only the plan's usage windows, so once a weekly window reaches 100% every Codex worker waits for its reset even with credits left (it waited two days with 59,005 credits). With `TAUCETI_CODEX_CREDIT_FLOOR` set (QPainleve: 20000 in each worker's `env`), a spent window the credits extend reads as over pace: `ignore_quota` workers run, paced workers still wait, and spending stops at the floor or when the overage limit is reached. Unset, behaviour is upstream's | `tauceti_worker/codex_credits.py`, `tauceti_worker/quota.py` (`_codex_from_payload`), `tests/quota_codex_credits.py`, `tests/run-all` | upstream's pacer accounts for Codex credits |
| Use the q-painleve-lean TauCetiTools fork | The worker reads Tools' survey contract to decide which merge-queue recovery requests to act on. Upstream's contract trusts only Tau Ceti's automation, so the QPainleve sweep's requests (posted as `qpainleve-automation[bot]`) were ignored. The fork's `downstream` adds trusted logins from `TAUCETI_REBASE_AUTHORS` (QPainleve: `qpainleve-automation[bot]` in each worker's `env`). `[tool.uv] override-dependencies` resolves every `tauceti-tools` requirement, including `tauceti-review`'s, to the fork at the same commit as QPainleve CI | `pyproject.toml`, `tauceti`, `.github/scripts/tools-pin.sh` | the upstream Tools contract lets a downstream name its own sweep App |
| Read the live author claims before claiming a roadmap target | A free-choice author invents its own slug, so `claim.sh acquire` refuses only an identical one, and work without a PR yet shows up nowhere else. Several workers on one roadmap area then author the same target under different slugs: QPainleve #296 and #297, `sum-basemultiplicity-le-boundaryintersection` and `boundary-base-multiplicity-bound`, both acquired on 2026-11-23. The roadmap prompt now lists the live `author/<target-roadmap>/` claims (`claim.sh list --full`) before claiming, and treats a live claim on the same target under any wording as taken | `prompts/roadmap.md`, `prompts/v0/roadmap.md`, `tests/roadmap_claim_list.py`, `tests/run-all` | upstream's roadmap prompt or claim keys keep agents from authoring a target another agent holds under a different slug |
| Aim roadmap PRs at ~1200–2000 lines | QPainleve's policy: its roadmap PRs stayed well below upstream's ~500–1200 (median 363 of the last 60 merged on 2026-11-23), so the target is raised. The prompt's next sentence still lets a shorter PR that closes a milestone beat a longer peripheral one. The guidance is under "Hard rules of the repo", which an `extra_roadmap_prompt` cannot override, so the number itself changes | `prompts/roadmap.md`, `prompts/v0/roadmap.md`, `tests/roadmap_pr_size.py`, `tests/run-all` | upstream lets a project set its roadmap PR size target in configuration |
| Ask roadmap PRs for coherent units instead of "smaller-but-green" | QPainleve's policy: work should not be released in meaningless small pieces. With the ~1200–2000 line target, the 298 roadmap PRs merged from 2026-11-24 00:49 to 2026-11-25 02:00 still had a median of 276 added lines and none reached 1200. Upstream's "smaller-but-green beats bigger-but-broken" is replaced by "Avoid meaningless piecemeal PRs: open a PR for a coherent, substantial unit of work." The milestone sentence before it stays. It is under "Hard rules of the repo", which an `extra_roadmap_prompt` cannot override | `prompts/roadmap.md`, `prompts/v0/roadmap.md`, `tests/roadmap_pr_units.py`, `tests/roadmap_pr_size.py`, `tests/run-all` | upstream lets a project set its roadmap PR size guidance in configuration |
| Restore TauCeti from its public cache before each round, and never build it | Without a root-package cache service (`TAUCETI_CACHE_SERVICE` unset), a round sets up only the shared Mathlib view, so after a TauCeti pin change each QPainleve worker compiled TauCeti from source in its own checkout, which takes unrealistically long (2026-11-23). When an `[[upstreams]]` entry has both cache URLs, the round first runs Tools' `scripts/dependency-cache-get.py` (the step CI runs) and hands its Lake settings to the agent; a failed fetch does not start the round. The shared "Build cache preparation" paragraph of every prompt says never to build TauCeti from source and how to fetch its cache after a pin change | `tauceti_worker/agents.py`, `tests/dependency_cache_round.py`, `tests/run-all` | upstream's worker restores pinned upstream packages from their caches |
| Tell local verification when the round's PR is an approved large refactor | QPainleve's #949 sat at the 2000-removed-line review cap while its reviews kept asking for reuse and relocation; fix agents bent the patch (restored line wrapping) to stay under it. PR CI lifts the caps for an admin `large-refactor` label, but local verification is offline and always applied them. A PR round now reads the same evidence (`ci_git.large_refactor_approved`, PR-wide in the Tools fork) and sets `TAUCETI_LARGE_REFACTOR=1`; every checkout clears it first | `tauceti_worker/github.py` (`large_refactor_approved`), `tauceti_worker/work_units.py` (`export_large_refactor`), `tauceti_worker/agents.py`, `tests/large_refactor_env.py` | upstream local verification lifts the review caps for an approved large refactor |
| Skip build disk admission for review-only rounds | Reviews do not build Lean. A temporary dip in free space could leave every reviewer waiting for the build reserve. Mixed and unrestricted rounds still check disk space. | `tauceti_worker/cli.py`, `tauceti_worker/round.py`, `tests/retention.py` | upstream exempts review-only rounds from build disk admission |
| Read the self-tested repository and Lean root from the project | With `self_tested = true` and `TAUCETI_VERIFY_HELPER=1`, QPainleve workers can label locally verified changes under the configured Lean root. Reviews can start while PR CI runs. | `tauceti_worker/self_tested_label.py`, `tauceti_worker/agents.py`, `tests/self_tested_label.py` | upstream uses the active GitHub project for self-tested labels and instructions |
| Preserve lazy builds for deleted modules | The pinned Tools reports only the first full-scope reason. Check all changed paths for other reasons before supplying deletion metadata to the build planner. The audit scope stays full. | `tauceti_worker/verification_scope.py`, `tests/verification_lazy.py` | QPainleve pins Tools with TauCetiProject/TauCetiTools#525 |

## Running

The QPainleve fleet runs from this checkout's own environment (`uv sync`), with its own
runtime and state directories, so other fleets on the same login (each with its own checkout and
`workers.toml`) are unaffected by it. `~/.local/bin/tauceti-qpainleve` sets:

| Variable | Value |
| --- | --- |
| `TAUCETI_RUNTIME_DIR` | `$XDG_RUNTIME_DIR/tauceti-qpainleve` |
| `TAUCETI_WORKERS_STATE_DIR` | `~/.local/state/tauceti-qpainleve/workers` |

and runs `tauceti workers --config ~/.config/qpainleve/workers.toml` from this checkout's `.venv`.

## Taking a new upstream

Merge often; each change above is small so that merges stay clean.

```sh
git fetch upstream main
git push origin upstream/main:main   # keep main a mirror of upstream
git switch downstream
git merge upstream/main              # never rebase or force-push downstream
# Keep the Tools SHA in pyproject.toml and tauceti aligned with QPainleve/tauceti.toml.
.github/scripts/tools-pin.sh apply
tests/run-all -j 12
git push origin downstream
uv sync
```

Then deploy as upstream's [rolling deploys](docs/workers.md#restarts-and-rolling-deploys) describe:
restart the manager with `tauceti-qpainleve workers manager-stop --leave-workers` and
`tauceti-qpainleve workers apply`, then `tauceti-qpainleve workers restart ID` for each worker.

On a conflict in a listed file, take upstream's version and reapply that change. Check each
"Remove when" condition after the merge and drop changes upstream now covers.
