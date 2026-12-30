# EvidenceDesk — Gemini ADK Research Auditor

**A hands-on agent engineering portfolio project | Pester Mbhetse**

EvidenceDesk explores a common problem with AI research: an answer can sound confident even when a source disagrees, sources conflict, or no evidence exists. The workflow separates information retrieval, critique and revision so each stage's output can be inspected.

Inspired by Pester's December 2026 Google Skills labs using Gemini, Google Search, and a sequential critic/reviser workflow. This is an original AI-assisted educational implementation with fictional data. It doesn't contain copied course lab code, account IDs, traces from the lab, or actual credentials.

![Verified offline ADK execution trace](reports/execution_trace.png)

## Three agents, two modes

| Agent in ADK's local developer UI | Responsibility | Cost and verification |
| --- | --- | --- |
| `offline_auditor` | Search a fictional evidence corpus, classify claims, revise with source IDs | **No model or API key**. Actual ADK state handoff and local API tested. |
| `google_search_agent` | Research public facts using the Gemini Google Search tool | Requires your own authorized credentials; runtime not tested here. |
| `live_auditor` | Search-grounded Gemini critic followed by a reviser | Agent graph and state placeholder configuration tested; live search/model calls not tested. Costs and quota depend on provider. |

The offline pipeline uses actual ADK `SequentialAgent` with deterministic `BaseAgent` subclasses. The live variant uses two LLM agents, with the critic's `output_key="audit_notes"` passed to the reviser through a state placeholder. The standalone search agent can be used separately.

```mermaid
flowchart LR
    A[Structured claims] --> B[Evidence Search]
    B -->|audit_ledger| C[Critic]
    C -->|audit_findings| D[Reviser]
    D --> E[Revised statement + source IDs]
```

## 60-second local demo (standard library only)

Python 3.12 recommended. Clone this repository and run:

```bash
python run_demo.py
python run_demo.py --claim "weekday_close=20:00" --claim "childcare=available"
```

Input is deliberately structured: one `field=value` assertion per line. This is **not** free-form claim extraction or an LLM. The bundled corpus consists of five fictional community-hub documents. Exact field retrieval prevents unrelated evidence from being presented as support.

The six-claim example contains two supported, two contradicted, one conflicting and one unknown claim. The reviser only emits a canonical fact if the sources agree; for conflicts or missing evidence it explicitly abstains.

## Run the actual ADK workflow (no API key)

```bash
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python run_adk_demo.py --json reports/adk_trace.json
python -m unittest discover -s tests -v
```

The trace records the names of the three actual emitted ADK events, relevant state keys and outputs. It intentionally omits session IDs. The visual above is rendered from this real local run, not a screenshot of live Gemini.

For the ADK developer UI:

```bash
# Linux/macOS:
export PYTHONPATH="$PWD"
# Windows PowerShell equivalent: $env:PYTHONPATH = (Get-Location).Path
adk web --host 127.0.0.1 --port 8000 agents
```

Open http://127.0.0.1:8000, select `offline_auditor`, then paste:

```text
weekday_open=08:00
weekday_close=20:00
visitor_fee=R0
wifi=unlimited
holiday_open=09:00
childcare=available
```

The local developer UI's API was tested with the actual offline agent and a two-claim request. The built-in server is **development-only** and unauthenticated; never expose it to the public internet.

## Optional: Gemini + Google Search

Only use this when you have your own authorized Gemini account and understand its pricing and quotas. Do not copy temporary Google Skills/Qwiklabs credentials.

1. Copy `.env.example` to `.env`.
2. Add your own `GOOGLE_API_KEY` and set `GEMINI_MODEL` to a Gemini model available to your account that supports Google Search grounding. The sample uses `gemini-3.8-flash`.
3. Launch the local ADK UI as above, choose `google_search_agent` for independent research or `live_auditor` for a critic/reviser audit.
4. Inspect the search grounding metadata in the event trace, not only the final agent text.
5. Use public non-sensitive queries only. If grounding fails or is missing, treat results as unverified. Do not use the outputs for high-stakes decisions.

Example: "Audit this claim using reliable sources: Python uses indentation to define blocks."

The live agents use Google's built-in Google Search tool and direct state passing. These prompts are guardrails, not guarantees. Reviser citations are model text; verify them against the critic's actual grounding metadata. For any production integration, display search suggestions when required by Google's grounding terms, enforce budgets and authentication, and independently validate citations. No real live model request was made during development.

## Evidence and tests

- **11 automated tests passed** on Python 3.12 with google-adk 2.17.1, including actual no-key ADK event sequencing and state transfer, graph configuration, conflicting and unknown evidence, input validation, instruction-like data and session reset.
- `reports/fixture_demo.json` contains the complete deterministic evidence ledger.
- `reports/adk_trace.json` records the actual offline ADK workflow result.
- `reports/execution_trace.png` documents the measured trace.
- No employer data, account IDs, keys, personal records or live responses are included.

ADK 2.17.1 emits a deprecation warning for `SequentialAgent` in favor of the newer Workflow API; this project intentionally uses the pattern from the lab, pinned for reproducibility. Upgrade in a future lab and test behavior before changing versions.

## Docs

- [Google ADK sequential workflows](https://adk.dev/agents/workflow-agents/sequential-agents/)
- [Google Search tool and grounding requirements](https://adk.dev/integrations/google-search/)
- [ADK search grounding](https://adk.dev/grounding/google_search_grounding/)

**Next challenge:** implement a new structured fixture and add a regression test proving unsupported claims are never promoted to facts.

To regenerate the visual: install `requirements-visuals.txt`, run `python run_adk_demo.py --json reports/adk_trace.json`, then `python render_trace.py`.
