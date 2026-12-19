# Sentinel resume roadmap: what a recruiter sees, and what to change

Prepared December 17, 2026 against GitHub `main` at `9467883`. Target roles: AI/LLM
engineer, ML engineer/MLOps, data scientist and AI software engineer.
Status: items 1-9 ran unattended on December 18, 2026, on local branch
`task/claude-resume-roadmap`. Later that day the owner restored the demo (A), approved
publishing and deploying the work with a visual redesign (B), and turned on GitHub Actions (C).
They then chose the MIT License (part of D).
Topics, a first release and items E-H are still open.

## Results of the December 18 run

| # | Status | What exists now | What is missing |
| --- | --- | --- | --- |
| 1 | **Done** | [Readiness endpoint](../../hosting/vercel/README.md#session-authority-and-limits), a clearer entry screen and a recorded-case fallback. Tests cover a missing function and an unreachable database. | Live since December 18. The outage itself was fixed when the owner ran the SQL in Neon. |
| 2 | **Done** | [README](../../README.md) with results and screenshots, plus a [docs guide](../README.md) | |
| 3 | **Done** | [Real-data benchmark](../ml/ulb-benchmark.md): 0.794 average precision against 0.744 for logistic regression | The gap is within noise. Only two days of data. |
| 4 | **Done** | [p1 error analysis](../ml/p1-error-analysis.md) | |
| 5 | **Done** | [Agent evaluation page](../evals/agents/results-2026-12-18.md) and a ready live plan | Three live runs are published (item F). In the [third](../evals/agents/live-run-3-2026-12-18.md), one AI call met its targets and the three-role version did not. No human review yet. |
| 6 | **Done** | [Frontend and readiness workflows](../ci/README.md#frontend-and-demo-checks). All three workflows pass on GitHub. | |
| 7 | **Partial** | [Dockerfile and Compose file](../runbooks/docker.md). The Compose file validates. | The images were not built, because Docker was not running. |
| 8 | **Done** | [Recovery race case study](../case-studies/recovery-race.md) | |
| 9 | **Done** | [Bullets for each role](SENTINEL-PORTFOLIO.md#bullets-by-role) | Docker, monitoring and LLM results are left out until proven. |

The rest of this page is the original plan from December 17.

## The short version

The engineering is strong, but a recruiter can't see it. The live workbench is down, the
best ML result isn't in the README, there is no CI badge or screenshot, and the model has
only been tested on synthetic data. Fix the demo first. Then put the evidence on the first
screen, and add one benchmark on real transactions.

## What a recruiter sees today

Checked December 17, 2026 on the public site and the public repository.

| They look at | What they find | Effect |
| --- | --- | --- |
| Live workbench | **Broken.** "Start a demo case" returns 503 `demo_admission_unavailable`. The IAF assistant and every `/v1` route also return 503. | The README's third step fails. This costs more than any missing feature. |
| Health check | `/healthz` returns 200 "ok" during the outage because it never touches the database. | Nobody was alerted. |
| Document reviewer | The page loads, and it runs in the browser without the database. | This is the safe link to share until the workbench is fixed. |
| README, first screen | Clear purpose, but no measured result, screenshot or CI badge. | A quick skim misses the strongest evidence. |
| ML result | 0.817 average precision against 0.455 for the rule baseline. It isn't in the README; you have to open `docs/ml/model-card.md` or similar. | A strong baseline comparison is buried. |
| AI agent quality | Evaluation tooling exists, but no results are published. The public demo uses deterministic roles, not an LLM. | AI engineer reviewers will ask for this first. |
| CI | A backend workflow exists, but GitHub Actions is disabled. | Tests can't be confirmed from outside. |
| Running it locally | Needs Python, uv, Node and native PostgreSQL. There is no Docker file. | Few reviewers will get it running. |
| Repository | Public, with no license, topics or release. 428 of 1,268 tracked files are in `docs/`, including 71 AI prompts and 73 reviews. | Good material is hard to find. Several documents still call the repository private. |

**Likely cause of the outage:** the deployed request limiter calls a database function that
[request-limits.sql](../../hosting/vercel/request-limits.sql) creates. The
[November 16 handoff](../handoff/CODEX-sentinel-hardening.md) recorded a 503 from the same
endpoint before that SQL was applied. A paused or unreachable Neon database would look the
same from outside, so confirm in Neon.

## What hiring sources say

- A hiring manager's [checklist for AI engineers](https://www.louisbouchard.ai/what-i-look-for-when-hiring-ai-engineers/)
  asks for one to three finished projects with a real test set, a baseline, error analysis,
  deployment, monitoring and setup steps that work in a fresh clone. The red flags are no
  baseline, incorrect technical claims and dead repositories. Candidates must be able to
  defend their own choices.
- In [2,000 recent ML engineer postings](https://scoutify.com/jobs/machine-learning-engineer/skills/)
  (November 17, 2026), CI/CD appears in 27%, AWS in 25%, observability in 23%, PyTorch in
  21% and Docker in 15%.

These are one person's view and one job board. Use them for direction, not as proof.

## Scheduled updates (December 18, 2:01 AM MST)

They run in this order, so an early stop still leaves the most valuable work finished.

| # | Update | Done when | What it adds to the resume |
| --- | --- | --- | --- |
| 1 | **Make the demo fail gracefully.** Add a readiness check that tests the database, and a clear "live demo unavailable" screen that leads to the recorded case. | Tests show the check fails when the database or limiter function is missing, and the screen offers the recorded case. | Reliability, monitoring |
| 2 | **Rebuild the README's first screen.** Results table with baselines, real screenshots, a short "hard problems solved" list and a docs index. Correct the outdated "private repository" statements in current documents. | A reader finds the problem, the proof and the demo without scrolling past the first section. Every number links to its source. | Makes everything else visible |
| 3 | **Benchmark on real transactions.** Use the ULB card dataset already on this machine (284,807 rows, 492 fraud). Compare a simple rule, logistic regression and gradient boosting with a time-based split, calibration and a cost-based threshold. | The protocol is committed before the test set is scored. The report has baselines, intervals, error analysis and limits. | "Evaluated on real anonymized transactions", which answers the synthetic-only objection |
| 4 | **Publish ML error analysis.** Explain where p1 fails, using its frozen results. One example: it flags 47 of 76 legitimate micro-payment transactions. | A one-page analysis using only published p1 outputs. p1 itself is unchanged. | Shows judgment beyond a single score |
| 5 | **Publish an agent evaluation page.** Run the existing development cases with the deterministic comparators, and prepare the exact plan for a live LLM comparison. | A results table labelled as a tooling check, not LLM quality, plus a ready command for item F. | LLM evaluation, once F is done |
| 6 | **Complete CI.** Add a frontend workflow (typecheck, tests, build) and a scheduled readiness check of the live site. | Workflows are valid and their commands pass locally. They stay unproven on GitHub until item C. | CI/CD |
| 7 | **One-command setup.** Dockerfile and Compose file for the API, PostgreSQL and web app. | The Compose file validates. The image build is tested only if the base images are already cached; otherwise it is reported as untested. | Docker, reproducible setup |
| 8 | **Write one engineering case study.** The recovery bug where a process forked after the process list was read, so cleanup lost track of a live child. | One page: symptom, failed fixes, root cause, test and remaining limit. | A prepared answer to "tell me about a hard bug" |
| 9 | **Refresh the resume pack.** Update [SENTINEL-PORTFOLIO.md](SENTINEL-PORTFOLIO.md) with bullets per role, using only results from items 1-8 that passed. | Each number has a source and scope. Untested items are left out. | Final wording |

### Rules for the unattended run

- Work in a new worktree on `task/claude-resume-roadmap`, created from `origin/main`.
  Local commits only, as PHANI465 with no co-author or AI trailers.
- No push, merge, deployment, GitHub settings change, live database change, LLM call or
  spending. No new dependencies or datasets: only the packages already in the lockfiles.
- p1's data, model, protocol and results stay frozen. Raw ULB rows are never committed.
- Record failed or skipped work as failed or skipped.
- Recommended model and effort: Opus 5.5 / High. The work mixes backend, ML evaluation and
  writing, and accuracy matters more than speed. The task itself uses your app's defaults.

## What only you can do

| # | Action | Why |
| --- | --- | --- |
| A | **Restore the demo.** In the Neon SQL Editor for `sentinel-demo-db`, run [request-limits.sql](../../hosting/vercel/request-limits.sql) as the database owner, then select "Start a demo case" on the site. If it still fails, check whether the database is paused. | Highest value and probably the quickest fix. It needs your database access. |
| B | **Review the overnight branch**, then decide on merge, push and [deployment](../../hosting/vercel/README.md). | Nothing goes public without you. |
| C | **Enable GitHub Actions.** Standard runners are [free for public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions), so the earlier cost concern no longer applies. | Turns the tests into public proof and allows a CI badge. |
| D | **Confirm the repository should be public**, then choose a license and add topics and a first release. The decision record still says private. Your ASU email appears in 100 files and local folder paths in 184. A quick pattern scan found no keys; it was not a full secret audit. | Without a license, others have no clear permission to reuse the code. |
| E | **Record a 60-90 second video** of one finding traced to its source and one approved case. | Covers you whenever the live demo is down. |
| F | **Approve a small live LLM evaluation** within your included subscription quota. | The largest remaining gap for AI/LLM engineer roles. |
| G | **Run the pilot** with three to five people using the [existing runbook](../runbooks/invited-document-pilot.md). | Real user feedback is stronger than another feature. |
| H | **Practise defending five choices**: PostgreSQL, time-based splits, average precision, human approval and the three-role design. Explain how you directed and reviewed the AI assistants. | The public history shows AI-assisted work, so expect the question. |

## Resume wording

**You can use these now:**

- Built a fraud investigation workbench with FastAPI, PostgreSQL, React and TypeScript,
  with human approval and idempotent simulated actions. The November 16 release passed
  1,108 backend tests on Ubuntu.
- Selected a gradient boosting model over rule and logistic baselines on a time-ordered
  synthetic test set of 18,597 transactions, reaching 0.817 average precision against
  0.455 for the rule.
- At a fixed budget of 15 alerts a day, the model caught 101 of 109 synthetic fraud cases.
  The rule baseline caught 84.

Sources: [model card](../ml/model-card.md) and
[hardening handoff](../handoff/CODEX-sentinel-hardening.md). Keep the word "synthetic".
The average-precision interval is 0.697-0.914 because the test set has only 109 fraud cases.

**You can use these only after the work is done.** Fill the blanks from measured results:

- After item 3: "Benchmarked fraud models on 284,807 real anonymized card transactions,
  reaching [AP] against [baseline AP] on a time-based holdout."
- After items 6 and C: "Automated backend and frontend checks with GitHub Actions."
- After items 5 and F: "Evaluated an LLM investigator on [n] cases against a deterministic
  baseline, measuring [metric] and failure modes."
- After item G: "Ran a pilot with [n] reviewers and changed [x] based on their feedback."

**Until item A is done,** link recruiters to the
[document reviewer](https://agentforge-sentinel.vercel.app/?sample=purchase#review)
instead of the workbench.

## Left out on purpose

- **Kubernetes, microservices and a message queue.** Nothing measured needs them, and you
  would have to defend them in an interview.
- **OCR, customer logins and private uploads.** Large projects with little resume gain now.
- **More agents or frameworks.** Evaluation results for the current design are worth more.
- **Rewriting Git history.** The newest public commit, `9467883`, has a co-author trailer
  that your attribution rule excludes. Changing it would need a force-push.
