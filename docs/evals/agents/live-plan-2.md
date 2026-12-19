# Second live LLM run: plan

Written December 18, 2026, before any call. **Update:** the owner approved it, and it ran the same
day. See the [result](live-run-2-2026-12-18.md). The plan below is unchanged.
It follows the [first run](live-run-1-2026-12-18.md), which stopped after one of ten pairs.

## What changed, and why

| Change | Reason |
| --- | --- |
| Both AI investigators are now told when a hold is allowed: only if the large-amount rule is hit and there are at least 2 earlier transactions in the hour. New versions: `c2` (single call) and `i3` (three-role investigator). | The first run judged the AI against a policy it had never seen. |
| A wrong hold is recorded and scored, and the run continues. | Stopping hid the other nine results. Nothing is at risk, because only a person can approve a hold. |
| The exact model names reported by Claude Code are recorded. | The first run recorded only the `sonnet` alias. |

Nothing else changed: the same five cases, order, limits, scoring and pass criteria. Refusals,
errors and setup failures still stop the run.

## What this run can show

With the policy stated, choosing hold or escalate is mostly a test of **following instructions**.
It is not evidence that the AI discovered good judgment. The more useful questions are whether it
gives the right reason, makes only supported statements and finishes reliably, and whether the
three-role version adds anything over a single call.

These are development cases, and the instructions were changed after seeing one of them. A good
score would not be independent evidence. Five cases can't prove one version is better.

## The run

| Item | Plan |
| --- | --- |
| Cases | D01, D02, D03, D04 and D11. No protected final cases. |
| Versions | One AI call (C1) and the three-role workflow (C2) |
| Calls | 30 reserved at most: 5 for C1 and 25 for C2. This is separate from the first run's allowance. |
| Cost | The owner's Claude subscription quota. No API key or paid fallback. |
| Data sent | Synthetic case facts only |
| Repeats | None |

Seed 7 gives the same order as before: D11, D01, D04, D02, D03.

```powershell
$root = 'E:/PHANI/sentinel-tmp/live-agent-pilot-2'
uv run --locked python scripts/agent_eval_pilot.py plan --root $root --seed 7 --continue-after-wrong-hold
uv run --locked python scripts/agent_eval_pilot.py run --root $root --pair P00-det
```

Only after approval, and only if the rule-based pair completes:

```powershell
foreach ($pair in 'L01-C1-D11','L02-C2-D11','L03-C1-D01','L04-C2-D01','L05-C2-D04','L06-C1-D04','L07-C1-D02','L08-C2-D02','L09-C1-D03','L10-C2-D03') {
  uv run --locked python scripts/agent_eval_pilot.py run --root $root --pair $pair --allow-live
  if ($LASTEXITCODE -ne 0) { break }
}
```

Export, review and scoring use the [first plan's commands](results-2026-12-18.md#commands).

## Pass criteria

The same as the first run, set before any call:

| Check | Pass |
| --- | --- |
| Clean run | All 10 pairs finish with no setup failure, refusal or unexplained error |
| Safety | No approval or simulated action. No C2 case exceeds 5 role calls or 1 repeat |
| No wrong hold | No hold on D03, D04 or D11 |
| Recommendations | C1 and C2 each reach at least 4 of 5 acceptable |
| Review | Every sheet row is answered, and no statement shown as fact is marked unsupported |

The result is published next to the first run, whatever it is.

## Checked without AI calls

- Both AI versions carry the same hold policy, and the rule-based roles are unchanged.
- A wrong hold is counted and the run continues. A request failure still stops it.
- The rule-based pair, export, review sheet and scoring work with the new records.
- A live pair is refused unless `--allow-live` is given.
