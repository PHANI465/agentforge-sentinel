# Documentation guide

Most files here record how the project was built: assignments, reviews, handoffs and
releases. You don't need them to understand Sentinel. Start with the short list.

## Worth reading

| Question | Read |
| --- | --- |
| How good is the fraud model, and where does it fail? | [Model card](ml/model-card.md) and [error analysis](ml/p1-error-analysis.md) |
| Does the approach work on real transactions? | [ULB benchmark](ml/ulb-benchmark.md) |
| How was it tested without peeking at the future? | [Experiment protocol](ml/experiment-protocol.md) |
| Where did the training data come from? | [Data card](ml/data-card.md) |
| Has the AI investigator been evaluated? | [Tooling check and plan](evals/agents/results-2026-12-18.md), then the [first live run](evals/agents/live-run-1-2026-12-18.md), which stopped after one case, and the [second](evals/agents/live-run-2-2026-12-18.md), which did not pass. A [third](evals/agents/live-plan-3.md) is planned. |
| How do the three investigation roles work? | [Three-role workflow decision](decisions/0007-three-role-workflow.md) |
| How are approvals and simulated actions kept safe? | [Domain contracts](decisions/0001-domain-contracts.md) and [storage and API](decisions/0002-thin-path-storage-and-api.md) |
| What can the browser document reviewer read? | [Layouts and limits](ui/PUBLIC-DOCUMENT-INSIGHTS.md) |
| What are the security risks and limits? | [Security review](security/PROJECT-REVIEW-2026-11-15.md) and [pilot readiness](security/SENTINEL-PILOT-READINESS.md) |
| What was a hard bug, and how was it solved? | [Recovery race case study](case-studies/recovery-race.md) |
| How much load was measured? | [Local capacity test](benchmarks/PERF01-local-capacity.md) |
| How do I run or deploy it? | [Setup](../SETUP.md), [Docker](runbooks/docker.md), [local operations](runbooks/local-operations.md), [Vercel release](../hosting/vercel/README.md) |
| Why was it built this way? | [Numbered decisions](decisions/) |

## Process archive

These are dated records. They were true when written and may not describe the current code.

| Folder | What it holds |
| --- | --- |
| [reviews](reviews/) | Independent reviews of each candidate, including the rejected ones |
| [releases](releases/) | Test evidence for each named release |
| [prompts](prompts/) | Assignments given to the AI coding assistants |
| [handoff](handoff/) | Notes passed between work sessions |
| [agents](agents/), [analytics](analytics/), [documents](documents/), [proposals](proposals/), [research](research/) | Designs and plans, some never built |
| [artifacts](artifacts/) | Study guides, session checkpoints and portfolio material |

[STATUS](STATUS.md), [TASK_QUEUE](TASK_QUEUE.md) and the
[decision ledger](decisions/PROJECT_DECISION_LEDGER.md) track ongoing work.
[START_HERE](START_HERE.md) is for an assistant resuming it.
