# AgentForge Sentinel

**A fraud investigation workbench that finds suspicious payments, shows the evidence, and leaves the decision to a person.**

Built by **Phaneendra Gavara** with Python, FastAPI, PostgreSQL, React, TypeScript and scikit-learn.
Case data is synthetic and every action is simulated.

[![Backend tests](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/backend.yml/badge.svg?branch=main)](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/backend.yml)
[![Frontend tests](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/frontend.yml/badge.svg?branch=main)](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/frontend.yml)
[![Live demo check](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/demo-readiness.yml/badge.svg)](https://github.com/PHANI465/agentforge-sentinel/actions/workflows/demo-readiness.yml)

[**Review a sample invoice**](https://agentforge-sentinel.vercel.app/?sample=purchase#review) ·
[Walk through a recorded case](https://agentforge-sentinel.vercel.app/walkthrough.html) ·
[Open the live workbench](https://agentforge-sentinel.vercel.app/workbench) ·
[Documentation guide](docs/README.md)

![The Sentinel home page. An invoice, purchase order and delivery note sit side by side, with the $120 price and the 150 units delivered circled in red.](docs/assets/home.png)

## Results

| What was measured | Result | Compared with | Source |
| --- | --- | --- | --- |
| Fraud ranking on a later time period (average precision, 18,597 **synthetic** transactions, 109 fraud) | **0.817** (95% interval 0.697 to 0.914) | Rule 0.455, best logistic regression 0.622 | [Model card](docs/ml/model-card.md#results-frozen-test-days-116150-18597-rows-109-fraud-synthetic-truth), [where it fails](docs/ml/p1-error-analysis.md) |
| Fraud caught at 15 alerts a day, same test period | **101 of 109**, with 409 false alarms | Rule 84 of 109, with 426 false alarms | [p1 test report](evals/ml/p1/report.md) |
| Fraud ranking on **real**, anonymized card transactions (average precision, later time period, 74 fraud in 56,746) | **0.794** (95% interval 0.670 to 0.893) | Logistic regression 0.744, best simple rule 0.048. The lead over logistic regression is within noise. | [ULB benchmark](docs/ml/ulb-benchmark.md) |
| Backend tests on GitHub Actions, December 18 (Ubuntu) | **1,123 passed**, 1 allowed skip | | [Public run](https://github.com/PHANI465/agentforge-sentinel/actions/runs/50387641278) |
| Frontend tests on GitHub Actions, December 18 (Ubuntu) | **271 passed** | | [Public run](https://github.com/PHANI465/agentforge-sentinel/actions/runs/50387641296) |
| LLM investigator on five new **synthetic** cases (acceptable recommendations) | **5 of 5** for one AI call | 3 of 5 for a three-role workflow, which took about 11 times as long. Small test, no human review yet. | [Evaluation](docs/evals/agents/live-run-3-2026-12-18.md) |
| Document checks on labeled synthetic files | **22 of 22** expected outcomes across 14 scenarios | Includes normal controls | [Release record](docs/releases/DOCUMENT-INSIGHTS-GITHUB.md) |
| Amounts read from three official U.S. Treasury reports | **9 of 9** matched | Values transcribed separately from the PDFs | [Evaluation](docs/security/SENTINEL-PILOT-READINESS.md#official-document-evaluation) |

The two model results are separate experiments and can't be compared. The synthetic fraud patterns are learnable by design, and the real data covers only two days. Neither shows how the model would perform at a bank.

## What it looks like

| A finding, traced to its source | A proposal, waiting for a person |
| --- | --- |
| ![The document reviewer flags a 20 dollar unit price difference between an invoice and its purchase order, and shows the matching purchase order row.](docs/assets/document-finding.png) | ![The case workbench lists the evidence and the investigation result, then waits for Approve or Reject.](docs/assets/workbench-approval.png) |

Both are unedited captures of the app running locally on synthetic data.

## Hard problems solved

- **Cleaning up without losing a live process.** A process could fork after the process list was read, so cleanup forgot a running child. Review rejected three versions before the fix held. [Case study](docs/case-studies/recovery-race.md)
- **Actions that run once, even when retried.** The server checks the approval and returns the first result on a retry. [Test](tests/test_thin_path.py) · [Design](docs/decisions/0002-thin-path-storage-and-api.md)
- **No peeking at the future in ML evaluation.** Splits follow time, and validation uses only fraud labels that would have been known by then. [Protocol](docs/ml/experiment-protocol.md)
- **Limits shared by every server instance.** PostgreSQL counts requests, and the app's own database role cannot read or edit the counters. [SQL](hosting/vercel/request-limits.sql) · [Tests](tests/test_hosted_request_limits.py)

## Try it in three minutes

1. Open the [invoice and delivery example](https://agentforge-sentinel.vercel.app/?sample=purchase#review) and select **Try the sample**.
2. Open a finding's source and check the numbers yourself.
3. Follow the [recorded case](https://agentforge-sentinel.vercel.app/walkthrough.html), or start your own in the [live workbench](https://agentforge-sentinel.vercel.app/workbench). The first two steps and the recorded case work even when the live workbench is down.

[More sample documents](https://agentforge-sentinel.vercel.app/examples.html) ·
[What it checks](https://agentforge-sentinel.vercel.app/capabilities.html) ·
[IAF, the project assistant](https://agentforge-sentinel.vercel.app/iaf.html)

![Three Sentinel paths: private browser document review, synthetic case investigation with human approval, and a project knowledge assistant.](docs/assets/sentinel-overview.svg)

## What you get

| Experience | What it does | Where the data goes |
| --- | --- | --- |
| **Document insights** | Reads supported PDF, XLSX and DOCX layouts; reconciles balances and compares related invoices, orders, deliveries and payments. Shows source excerpts and charts. | Selected files and findings stay in browser memory. No document AI calls. |
| **Case workbench** | Scores synthetic transactions, records investigations, displays evidence and requires explicit approval before simulated execution. | Scoped synthetic records are stored by FastAPI and PostgreSQL. Public sessions expire after 30 minutes. |
| **IAF project assistant** | Retrieves curated explanations about the project and creator. Optional OpenAI passage selection chooses among approved answers. | Questions go to the server; only matched topic cues and public passages go to the optional model. Document review is separate. |
| **Local document worker** | Extracts public/synthetic CSV, XLSX and PDF files through the opt-in document API. | Files enter a local owned store. This is a separate setup from browser-only review. |

### A concrete example

An invoice bills **200 units at $120**, its purchase order agrees **$100 per unit**,
and its delivery record reports **150 units**. Sentinel can flag the **$20 unit-price
difference** and the **50-unit delivery gap**, then show the supporting records.
A changed payment destination can be compared with an independently trusted vendor baseline.

These are discrepancies to investigate. They do not establish fraudulent intent or
prove a document authentic. Missing fields and unsupported layouts can leave a check
**inconclusive** or **unavailable**, rather than passed.

## How it works

```mermaid
flowchart LR
    A[PDF / XLSX / DOCX] --> B[Local extraction]
    B --> C[Typed evidence + exact amount checks]
    C --> D[Findings + source locations]
    E[Synthetic transactions] --> F[Rule or registered ML scorer]
    F --> G[Case + bounded investigation]
    G --> H[Human approval]
    H --> I[Idempotent simulated action + audit]
```

The document path and case path are separate. A document finding cannot approve an action.
The public workbench uses deterministic investigations and rule scoring. The local app
also supports a registered scikit-learn model and optional bounded investigator adapters.

| Layer | Implementation |
| --- | --- |
| UI | React, TypeScript and Vite workbench; static HTML/CSS/JavaScript public site |
| Browser extraction | PDF.js, bounded Office ZIP parsing, Web Workers, exact minor-unit arithmetic |
| Backend | Python, FastAPI, Pydantic, PostgreSQL, scoped bearer sessions and restricted runtime grants |
| Investigation | Recorded analyst/investigator/reviewer workflow, bounded calls, checked claims, recovery |
| ML | Frozen synthetic p1 protocol, chronological evaluation and registered histogram gradient boosting model |
| Delivery | Vercel combined static/API package; Neon for the synthetic hosted demo |

## Data, privacy and limits

- The published p1 snapshot contains **82,819 synthetic transactions across 600 fictional accounts**. [Dataset and provenance](https://agentforge-sentinel.vercel.app/dataset.html).
- The browser library has **24 synthetic sample files** plus two labeled U.S. Treasury reports. Normal controls accompany discrepancy examples. [Layouts and limits](docs/ui/PUBLIC-DOCUMENT-INSIGHTS.md).
- The separate [real-data benchmark](docs/ml/ulb-benchmark.md) did **not** train p1 and isn't used by the app. Synthetic performance does not establish real-world fraud accuracy.
- Browser review accepts up to 10 supported files, **10 MB per file and 20 MB combined**, with a 40-page PDF limit. Older `.doc` files need conversion to `.docx`; scanned PDFs need OCR that this release does not provide.
- Browser review keeps files in the tab. Local worker uploads use local storage. Synthetic workbench sessions expire, but their database records are not automatically erased at expiry.
- There are no bank connections, real payment execution, production Reports screen, or validated customer-scale capacity claims.

The [November 15 security review](docs/security/PROJECT-REVIEW-2026-11-15.md)
records the original findings. See [pilot readiness](docs/security/SENTINEL-PILOT-READINESS.md)
for dependency updates, hosted safeguards and the official-document evaluation.

## Run locally

**Just the public document reviewer** — no database or model key:

```powershell
python -m http.server 8080 --bind 127.0.0.1 --directory public_site/static
```

Open `http://127.0.0.1:8080`. Document samples and the recorded walkthrough work locally;
the IAF API and live case links use the hosted service.

**With Docker**, see the [Docker guide](docs/runbooks/docker.md). The Compose file validates,
but the image build has not been tested yet.

**The full case workbench** without Docker uses Python 3.11+, uv, Node 22.12+ within the Node 22
series, and native PostgreSQL binaries.

```powershell
uv sync --locked --extra dev --extra ml
$env:SENTINEL_LIVE_CLAUDE = '0'
uv run --locked python scripts/local_stack.py up
uv run --locked python scripts/local_stack.py status
```

In another terminal, run `npm ci` and `npm run dev` inside `web/`. Open Vite's printed URL
and use the local token in `.agent/stack/session.json`; keep that file private.
From the project root, run `uv run --locked python scripts/local_stack.py smoke` to seed
and verify a synthetic case. Stop Vite with Ctrl+C and use
`uv run --locked python scripts/local_stack.py down` for verified stack shutdown.

The defaults need no model key. `up --scorer model` requires provisioned account profiles.
The local document worker requires its own locked environment and opt-in session grant.
[Setup](SETUP.md) · [Operator runbook](docs/runbooks/local-operations.md) ·
[Document worker setup](docs/security/DOC01-document-upload.md)

## Evidence and next steps

The badges at the top show the latest automated runs. Larger checks are tied to named releases:

| Release | Recorded evidence |
| --- | --- |
| [AN01-M1 integration](docs/releases/AN01-M1-main-integration-2026-11-14.md) | 1,099 Windows / 1,103 Ubuntu backend passes, one allowed live-provider skip each |
| [Document Review UI](docs/releases/DOC01-Part-C-main-integration-2026-11-14.md) | 266 frontend tests and 41 Windows Chromium cases |
| [Browser insights](docs/releases/DOCUMENT-INSIGHTS-GITHUB.md) | 56 Node tests, file-to-browser checks, 22 typed assertions across 14 scenarios |

The next product step is a small pilot for invited reviewers using synthetic and official
public documents. Reporting measurement remains a prototype. See the
[pilot runbook](docs/runbooks/invited-document-pilot.md) for the facilitator guide.

| Read next | Purpose |
| --- | --- |
| [Documentation guide](docs/README.md) | The few documents worth reading, separated from the process archive |
| [Security review](docs/security/PROJECT-REVIEW-2026-11-15.md) | Findings, evidence, priorities and verification limits |
| [Usage and scaling plan](docs/artifacts/SENTINEL-USAGE-AND-SCALING.md) | Practical demos, phased growth and useful metrics |
| [Resume, LinkedIn and profile guide](docs/artifacts/SENTINEL-PORTFOLIO.md) | Evidence-backed wording and a reusable personal-assistant profile |
| [Complete study guide](docs/artifacts/AgentForge_Sentinel_Complete_Project_Study_Guide_2026-11-08.md) | Full project idea and implementation history |
| [Start here](docs/START_HERE.md) | Durable context for a new contributor or assistant chat |

## License

Sentinel's own code is available under the [MIT License](LICENSE). Bundled third-party files keep
their own licenses: the [Geist font](public_site/static/LICENSE-Geist),
[PDF.js](public_site/static/vendor/pdfjs/LICENSE), [fflate](public_site/static/vendor/fflate-LICENSE.txt)
and the [document worker's dependencies](tools/document_worker/THIRD_PARTY_NOTICES.md). The
[external dataset](docs/data/external-dataset-register.md) is not included and has its own terms.

Owner: **Phaneendra Gavara / PHANI465**. Public reports and model/data
provenance retain their source credits. Vercel publication uses the
[combined release procedure](hosting/vercel/README.md); a GitHub push alone does not deploy it.
