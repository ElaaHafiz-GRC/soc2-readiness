# SOC 2 readiness

Assess SOC 2 readiness with synthetic evidence, Trust Services Criteria references, sample tests and gap tracking.

**ElaaHafiz-GRC** · Local portfolio lab with fictional Northstar Paper records. No certification or assurance opinion.

The [domain module](domain.py) contains the demonstration data and scoring or analysis rules.

![Running dashboard](dashboard.png)

## Demonstration
Inspect CC7.2 and open its failed sample under Tests. Add a dated retest for control 2 with zero exceptions and review the revised status. Export each tab for the audit preparation file.

Readiness requires a current excerpt and a passing latest sample by test date, then record ID. A current excerpt may predate the sample. Review relevance manually. Priority is 100 for failure, 90 for missing evidence and 60 for untested controls with evidence. Criterion references are illustrative and scope is partial.


Select an outcome bar to filter. Search includes record details. Export JSON includes filtered records and their revisions with portfolio-wide metrics. Print brief uses the visible dashboard.

## Run locally
Use Python 3.12+ in a fresh virtual environment and Node 22+ with npm. From this directory run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8912
```

Open http://127.0.0.1:8912. SQLite seeds on first run. Set LAB_DB to a fresh file path for a separate demo.

## Verified results

Windows checks on application commit `342086ea` passed using a clean source archive.

| Check | Result |
| --- | --- |
| TypeScript and production build | Passed |
| pytest | 4 passed |
| Playwright Chromium | Passed at desktop and mobile viewport sizes |

Evidence expiry, readiness and failed control tests are covered by [domain tests](test_domain.py), alongside [API tests](test_api.py) for input validation, persistence, stale edits and request origin checks. The browser run exercised editing, filtering, reload and export. The mobile check measured horizontal overflow at 390 pixels.

The test run emitted one Starlette deprecation warning about the HTTPX test client.

## Reproduce the checks
After building, run in this directory

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
```

The browser test writes desktop and [mobile](mobile.png) captures and edits only temporary data. Use a disposable LAB_DB for pytest if you want to avoid initializing the default file on import.

## Architecture
```mermaid
flowchart LR
  UI[React + TypeScript] -->|GET report| API[FastAPI]
  UI -->|POST records| API
  API --> Rules[domain.py]
  API -->|transaction| DB[(SQLite records and revisions)]
```

The domain schema drives form controls and server validation. Writes compare versions and recompute outcomes before commit. A failed validation rolls back both the record and revision. History uses UTC and is mutable by anyone with database access.

Single-user loopback only. No login or tenant isolation. Host checks, a custom write header, origin validation, a content security policy and parameterized SQL restrict the demo surface. Keep data synthetic, including exports. No external integrations or live enforcement.
