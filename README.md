# SOC 2 readiness & audit preparation

**What prevents the assurance team from presenting a defensible evidence package at the next walkthrough?**

**[Live Demo](https://elaahafiz-grc.github.io/soc2-readiness/)** · [Offline HTML](docs/index.html) · [Example executive PDF](example.pdf) · [Mobile view](mobile.png) · [Original lab](README-v1.md)

Open the self-contained demo locally by downloading `docs/index.html` and opening it in a browser. GitHub file view displays source.

The public demo runs entirely in your browser with synthetic records. Review flags are temporary. Use the local FastAPI edition to edit source records and save revisions.

![Running application dashboard](dashboard.png)

## Case study

Northstar Paper is fictional. This exercise uses synthetic data to demonstrate a decision process.

**Skills demonstrated** — Evidence acceptance, sampling, exception management, retesting and audit scheduling

Control 2 has two exceptions in twenty alert assignments. Inspect the workpaper, compare its sample with the approved evidence and review the related exception. In the full-stack lab record a later clean retest for control 2 and document resolution in the exceptions register. Check the review date before closing the gap.

## Snapshot findings

26 of 60 scenarios are ready for internal review. Eighteen lack accepted current evidence, ten have a failed latest test, and fifteen have open exceptions. These sets overlap.

**Recommended next step** — Create a unique work list by control ID. Separate requests for missing evidence from remediation of an observed failure, then retest the affected population.

These results describe the bundled synthetic exercise. Time-based values can change on local refresh or rebuild.

## Guided review

1. Use the summary and chart to identify the largest concentration. Select a nonempty bar to inspect its records.
2. Open a record, inspect the fields and set an analyst disposition. Close the detail pane. Export JSON to retain the full filtered selection with decisions.
3. Export the PDF to brief a stakeholder. It summarizes the portfolio and up to seven priority records from the selection. Reset the demo to clear the review.
4. For changes to the underlying records, run the local service below. Save a change and reopen the record to inspect revision history.

## How to interpret the metrics

The exercise applies five illustrative references across twelve business scopes. Each control requires at least one accepted, unexpired excerpt, a latest passing sample and no outstanding exceptions. Sample ties use the higher record ID. Failed tests and open exceptions take priority over pending work. The timeline orders control deadlines. The chart groups due work by audit month. Counts overlap when several requirements fail.

The analysis and demo fixtures are in [domain.py](domain.py). Reference material is provided for context. Local scoring choices and illustrative mappings have no official standing.

[AICPA 2017 Trust Services Criteria with revised points of focus (2022)](https://www.aicpa-cima.com/resources/download/2017-trust-services-criteria-with-revised-points-of-focus-2022) · [AICPA mapping resources](https://www.aicpa-cima.com/resources/article/get-mappings-relevant-to-the-soc-suite-of-services)

The [Microsoft SOC 2 implementation catalog](https://learn.microsoft.com/en-us/azure/governance/policy/samples/soc-2) provides additional identifier context. The scenarios are original illustrations.

## Architecture

```mermaid
flowchart LR
  UI[React and TypeScript] --> API[FastAPI validation]
  API --> Rules[Python analysis]
  API --> DB[(SQLite and revisions)]
  Fixtures[Synthetic fixtures] --> Rules
  Rules --> Snapshot[Build-time snapshot]
  Snapshot --> Static[Isolated HTML demo]
```

The browser demo has no backend or network dependency. It uses a build-time snapshot. Review flags live in the current tab and disappear on reload. Reset clears those flags and filters. The full-stack edition supports validated edits, optimistic version checks, transactional revisions and recalculation. Review flags remain temporary in both editions. V2 defaults to `portfolio-v2.sqlite`, leaving the original database alone. Use a new LAB_DB path for a separate exercise. Do not reuse a V1 file.

## Installation

Use Python 3.12 in a fresh activated virtual environment and Node 24 or newer with npm. From the repository root run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8912
```

Open http://127.0.0.1:8912. The build uses Python to generate the browser snapshot directly from the fixtures. It does not export your SQLite database.

## Tests and evidence

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
python verify_demo.py
```

Local Windows result — 7 passed, 1 warning in 21.84s. The Starlette test client emitted a deprecation warning. Both Chromium scripts passed. The local review also ran axe-core on the initial browser dashboard and parsed the downloaded PDF. The CI workflow repeats the build, pytest and browser scripts. [View GitHub Actions runs](https://github.com/ElaaHafiz-GRC/soc2-readiness/actions/workflows/verify.yml). Running the scripts regenerates screenshots and the PDF.

## Boundaries and authorship

Readiness is an internal triage signal. Sample representativeness, scope, independence, audit period and operating effectiveness require professional judgment.

Synthetic, single-user loopback exercise only. No login, tenant isolation, tamper-proof history, live enforcement or assurance opinion. Keep sensitive information out of forms and downloads. PDF output uses a short ASCII summary. Use JSON for full text. The portfolio was developed with AI assistance for implementation, documentation, fixtures and testing. It represents a simulated case study and makes no claim of employment, audit authority or certification.
