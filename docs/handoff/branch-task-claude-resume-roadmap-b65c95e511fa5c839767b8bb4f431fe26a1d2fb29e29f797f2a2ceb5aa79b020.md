# Handoff: task/claude-resume-roadmap

- Task and acceptance criteria: items 1-9 of [the resume roadmap](../artifacts/SENTINEL-RESUME-ROADMAP.md), an unattended run the owner scheduled
- Tool and worktree: Claude Code, `E:/PHANI/sentinel-wt/claude-resume-roadmap`
- Updated: December 18, 2026, MST
- State: ready for owner review. Nothing was pushed, merged or deployed.
- Code reference tested before this note: focused tests per item, listed below
- Final check evidence: run after this note's commit; see `.agent/last-check.json` and the final chat report
- Base: `origin/main` at `9467883`
- Owned/changed paths: `hosting/vercel`, `web/src`, `experiments/ulb_creditcard`, `tests/test_hosted_request_limits.py`, `tests/ml/test_ulb_benchmark.py`, `.github/workflows`, Docker files and documentation

## Implemented

- `/readyz` checks the database and the request limiter without using a guest start. The hosted entry screen explains the demo and leads to the recorded case on a 503.
- README first screen, two screenshots, `docs/README.md` and corrected repository visibility.
- `ulb1`, a separate benchmark on real anonymized transactions. The protocol is in `d695e51` and the results are in `f52c056`.
- p1 error analysis from published outputs, the agent evaluation page with a live plan, a case study and resume bullets.
- Frontend and demo-readiness workflows, a Dockerfile and a Compose file.

## Verified

- Hosted guard and readiness -> `pytest tests/test_hosted_request_limits.py` -> 9 passed on Windows with disposable PostgreSQL.
- Frontend -> `npm ci`, `npm run typecheck`, `npm test`, `npm run build` -> passed, 270 tests.
- Benchmark rules -> `pytest tests/ml/test_ulb_benchmark.py` -> 8 passed. `fit` and `test` with `--reproduce` both returned `{"reproduced": true}`.
- Agent tools -> C0 and C2-det over 15 development cases and the pilot preflight -> all attempts completed. The plan's deterministic commands were rehearsed.
- Docker -> `docker compose config` -> valid. The API and web steps ran outside Docker from a copy holding only the allowed files.
- Readiness workflow script -> passed against a ready stub, recovered from one 503, failed on a lasting 503 and on today's live site (404).

## Not verified / gaps

- The workflows have never run on GitHub, and the Docker images have not been built.
- The new hosted code is not deployed. The browser suites and the packaged hosted smoke were not run.
- No LLM was evaluated. Ubuntu was not used in this run.
- The live site still returned 503 on `/v1/session` during the run.
- `docs/artifacts/SENTINEL-PROFILE.json` is a dated profile and still says the repository is private.
- STATUS, TASK_QUEUE and the decision ledger were left for the integrator.

## Next action

The owner applies `hosting/vercel/request-limits.sql` to the demo database, then reviews this branch.

## Coordination and provenance

- No contract, migration, dependency or lockfile changed. p1 data, model, protocol and results are unchanged.
- ULB data: Machine Learning Group, Université Libre de Bruxelles, and Worldline. Licenses are in the dataset register. No rows are committed.
- Base image digests were read from Docker Hub's public tag listing. No image was pulled.
- Private evaluation output and scratch copies are under `E:/PHANI/sentinel-tmp/resume-roadmap-*`.
- Other worktrees and the main checkout were not edited.
