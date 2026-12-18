# Handoff: task/claude-resume-roadmap

- Task and acceptance criteria: items 1-9 of [the resume roadmap](../artifacts/SENTINEL-RESUME-ROADMAP.md), an unattended run the owner scheduled
- Tool and worktree: Claude Code, `E:/PHANI/sentinel-wt/claude-resume-roadmap`
- Updated: December 18, 2026, MST
- State: published on `main` and live on Vercel since December 18, 2026, with the owner's approval. Vercel runs source `de7cc66`; later commits change tests and documentation only.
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

- A visual redesign of the public site and workbench, added later on December 18. The colors follow three-part business forms: white invoice, canary order, pink delivery. Red marks a mismatch only.

## Verified

- Hosted guard and readiness -> `pytest tests/test_hosted_request_limits.py` -> 9 passed on Windows with disposable PostgreSQL.
- Frontend -> `npm ci`, `npm run typecheck`, `npm test`, `npm run build` -> passed, 270 tests.
- Benchmark rules -> `pytest tests/ml/test_ulb_benchmark.py` -> 8 passed. `fit` and `test` with `--reproduce` both returned `{"reproduced": true}`.
- Agent tools -> C0 and C2-det over 15 development cases and the pilot preflight -> all attempts completed. The plan's deterministic commands were rehearsed.
- Redesign -> 271 frontend tests, 56 site unit tests, three site browser suites, and the 19-case workbench and 10-case trace suites -> all passed on Windows. No sideways scrolling at 390 px. Text and control colors meet WCAG AA contrast.
- Docker -> `docker compose config` -> valid. The API and web steps ran outside Docker from a copy holding only the allowed files.
- Readiness workflow script -> passed against a ready stub, recovered from one 503, failed on a lasting 503 and on today's live site (404).

## Not verified / gaps

- The Docker images have not been built. The document upload browser suite was not run.
- No LLM was evaluated. Ubuntu was not used in this run.
- The live site returned 503 during the run. The owner then applied `request-limits.sql` in Neon, and `/v1/session` returned 401 twice afterwards.
- `docs/artifacts/SENTINEL-PROFILE.json` is a dated profile and still says the repository is private.
- STATUS, TASK_QUEUE and the decision ledger were left for the integrator.

## Next action

The owner decides on the live LLM evaluation. The MIT License was added on December 18, 2026 at their request.

## Coordination and provenance

- No contract, migration, dependency or lockfile changed. p1 data, model, protocol and results are unchanged.
- ULB data: Machine Learning Group, Université Libre de Bruxelles, and Worldline. Licenses are in the dataset register. No rows are committed.
- Base image digests were read from Docker Hub's public tag listing. No image was pulled.
- Private evaluation output and scratch copies are under `E:/PHANI/sentinel-tmp/resume-roadmap-*`.
- Other worktrees and the main checkout were not edited.
