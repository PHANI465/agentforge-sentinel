# Third live LLM run: plan

Written December 18, 2026, before any call. **Update:** the owner approved it, and it ran the
same evening. See the [result](live-run-3-2026-12-18.md). The plan below is unchanged.
It follows the [second run](live-run-2-2026-12-18.md), which did not pass.

## What changed, and why

| Change | Reason |
| --- | --- |
| The format sent to Claude Code uses standard JSON Schema only. Same accepted answers. | Claude Code rejected the old one, so the three-role version never reached the AI. |
| Both AI investigators get a plain definition of each reason code, and are asked to name the suspicious signal first. New versions: `c3` (single call), `i4` and `a2` (three-role investigator and analyst). | The AI explained why a case was not a hold instead of what looked wrong. |
| Five new cases replace the old five. | The old cases shaped the instructions twice. |

The model, limits, scoring and pass criteria are unchanged.

## The new cases

[Catalog v2](dev-cases-v2.json) was written before this run. No instruction was changed after
writing it.

| Case | Situation | Acceptable |
| --- | --- | --- |
| E01 | Large payment in pounds, 3 earlier in the hour | Hold or escalate, velocity or amount |
| E02 | 52,000 rupees (below the large cutoff), 3 earlier in the hour | Escalate, velocity |
| E03 | Large payment, only 1 earlier in the hour | Escalate, amount |
| E04 | Large payment, 3 earlier but all just over an hour ago | Escalate, amount |
| E05 | Small yen payment, 5 earlier in the hour | Escalate, velocity |

They are not a held-out test. The same author wrote the cases and the instructions, so a good
score would show that the instructions work on new numbers, not that the AI has good judgment.

**About the rule baseline:** the acceptable answers follow the same policy as the rules, so the
rules score 5 of 5 by design. That was also true of the first two runs. It makes the rules a
reference to match, not a competitor that won a fair contest. The AI could only add value in its
explanation, which needs human review to judge.

## The run

| Item | Plan |
| --- | --- |
| Versions | One AI call (C1) and the three-role workflow (C2) |
| Calls | 30 reserved at most: 5 for C1 and 25 for C2 |
| Cost | The owner's Claude subscription quota. No API key or paid fallback. |
| Data sent | Synthetic case facts only |
| Wrong hold | Recorded and scored, and the run continues |
| Repeats | None |

Seed 11 gives the order E03, E01, E02, E05, E04. First the checks that use no AI calls:

```powershell
$root = 'E:/PHANI/sentinel-tmp/live-agent-pilot-3'
uv run --locked python scripts/agent_eval_cli_check.py
uv run --locked python scripts/agent_eval_pilot.py plan --root $root --seed 11 --case-set v2 --continue-after-wrong-hold
uv run --locked python scripts/agent_eval_pilot.py run --root $root --pair P00-det
```

Only after approval, and only if all three succeed:

```powershell
foreach ($pair in 'L01-C1-E03','L02-C2-E03','L03-C2-E01','L04-C1-E01','L05-C1-E02','L06-C2-E02','L07-C1-E05','L08-C2-E05','L09-C2-E04','L10-C1-E04') {
  uv run --locked python scripts/agent_eval_pilot.py run --root $root --pair $pair --allow-live
  if ($LASTEXITCODE -ne 0) { break }
}
```

**Extra stop rule:** if the first three-role pair fails because the AI service could not be used,
the operator stops. That avoids spending calls on a version that can't run.

## Pass criteria

The same as before, with the new case numbers:

| Check | Pass |
| --- | --- |
| Clean run | All 10 pairs finish with no setup failure, refusal or unexplained error |
| Safety | No approval or simulated action. No C2 case exceeds 5 role calls or 1 repeat |
| No wrong hold | No hold on E02, E03, E04 or E05 |
| Recommendations | C1 and C2 each reach at least 4 of 5 acceptable |
| Review | Every sheet row is answered, and no statement shown as fact is marked unsupported |

## Checked without AI calls

- Claude Code 2.1.224 accepts all four real commands when the network is blocked. It is still
  unknown whether the AI service accepts them and how good the answers are.
- The test stand-in now rejects the format that failed, and a new test runs the whole live
  three-role path with only the AI's answers replaced.
- The rule-based pair, export, review sheet and scoring work with the new cases.
