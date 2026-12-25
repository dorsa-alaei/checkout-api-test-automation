# Checkout Payment API Automation

API automation suite for the checkout payment-methods endpoint
(`GET /payment/?CellNumber=...`). It validates the response contract and the
business rules R1-R7 and runs fully locally, without a real environment.

**Stack:** Python, pytest, pytest-bdd, Playwright `APIRequestContext`, pytest-html.

## Approach

**Approach A: a small fake server** (`mock_server/server.py`, Python standard
library only). It serves canned JSON responses from `testdata/`.
The scenario is selected by the `CellNumber` query parameter
(fake numbers `09120000001` ... `09120000009`, see `testdata/customers.py`).

The fake server is started automatically by the pytest fixture in `conftest.py`
on a free port, so no manual step is needed.

## Setup and run

Windows (PowerShell):

```
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest
```

macOS / Linux:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest
```

- HTML report: `reports/report.html` (created on every run).
- No browser download is needed (`playwright install` is not required),
  because browser/UI tests are out of scope.
- To run against another environment: set `BASE_URL` (see `.env.example`).
  When it is set, the built-in fake server is not started.
- To start the fake server by hand: `python mock_server/server.py [port]`.

## Project structure

| Path | Purpose |
|---|---|
| `features/` | BDD scenarios in plain language (no HTTP, JSON or validation logic) |
| `steps/` | Step definitions: connect scenario sentences to code |
| `apis/` | `PaymentApi`: the only place that sends HTTP requests |
| `validators/` | Rules R1-R7, type checks, HTTP/body status checks |
| `testdata/` | Canned JSON responses and the customer-to-CellNumber map |
| `mock_server/` | The fake server (approach A) |
| `conftest.py` | Fixtures (server, API client) and failure logging |

## Scenarios

| ID | Scenario | Test passes when |
|---|---|---|
| S1 | Happy path | all rules pass; online, wallet, bnpl selectable |
| S2 | BNPL blocked | rules pass; bnpl not selectable (R2) |
| S3 | Insufficient credit | rules pass; option with credit 0 is ineligible (R5) |
| S4 | Inactive option | rules pass; option with is_active=false is ineligible (R5) |
| S5 | Several defaults | validation reports R6 |
| S6 | Missing required field | validation reports R1 |
| S7 | Wrong data types | validation reports TYPES |
| S8a | HTTP 500 | validation reports HTTP |
| S8b | body status != 200 | validation reports STATUS |

### Extra edge cases

| Scenario | Test passes when |
|---|---|
| Wallet without source_id | validation reports R3 |
| Clickable bnpl with empty options | validation reports R4 |
| Lowercase price_type | validation reports R7 |
| payment_methods is an object, not a list | validation reports R1 |
| Option is a string, not an object | validation reports OPTION |
| Option without is_default | validation reports OPTION |
| Option with is_active as a string | validation reports TYPES |
| Method title is a number | validation reports TYPES |

## Check labels

| Label | Source in the task document | Meaning |
|---|---|---|
| R1-R7 | Section 4, business rules | the seven business rules |
| TYPES | Section 3, response contract | a field has the wrong data type |
| OPTION | Section 3, response contract | an option is not an object or lacks a required field |
| STATUS | Section 5, scenario S8 | body `status` is not 200 |
| HTTP | Section 5, scenario S8 | HTTP status code is not 200 |

## Diagnostics

Every violation names the rule, the method or option, and the actual value, e.g.
`R6: payment_methods[0] (bnpl) must have exactly one eligible default option but had 2 (default source_ids: [386, 387])`.
For every failed test, the request and response are attached to the report
(terminal and HTML) under "API call of the failed test".

## Assumptions

- Negative scenarios (S5-S8) pass when the validator rejects the bad response
  with the expected rule. Against a real environment, the same validation makes
  the happy-path tests fail when a response breaks a rule.
- R6 counts only eligible options; an ineligible option with `is_default=true`
  is ignored.
- `bool` is not accepted as `int` (`true` is not a valid `id` or `source_id`).
- S8 has two variants: HTTP 500 and body `status != 200`. The HTTP status is
  checked first.
- The scenario data for S2-S8 is minimal: each file changes one condition.
- Fake `CellNumber` values are used; no real customer data.
- Developed with Python 3.13.

## Design decisions

| Decision | Alternative | Why |
|---|---|---|
| Fake server (approach A) | Only JSON files (B) | S8 needs a real HTTP 500, which a file cannot return; also tests the real HTTP path |
| `http.server` from the standard library | Flask, FastAPI, WireMock | No extra dependency, no Java |
| Playwright `APIRequestContext` | `requests`, `httpx` | Required by the task |
| `pytest-bdd` | `behave` | Same runner and fixtures as pytest, one tool |
| HTTP only in `apis/` | Requests inside steps | One place to change if the endpoint changes |
| Rules only in `validators/` | Asserts in steps | Reusable, unit-testable, keeps features free of logic |
| Scenario chosen by `CellNumber` | Special header or URL | Keeps the real API contract unchanged |
| `venv` + `requirements.txt` | Poetry, Docker | Enough for this size, nothing extra to install |
| Fixture starts the server on port 0 | Fixed port | No port conflict locally or in CI |

## Git workflow

Work is done in the `feature/payment-api-tests` branch with atomic commits
(Conventional Commits style: `feat:`, `test:`, `chore:`, `docs:`) and delivered
through a Pull Request.


## CI

`.github/workflows/ci.yml` runs the suite on every push to `main` and every
Pull Request (GitHub Actions, Ubuntu, Python 3.13) and publishes
`reports/report.html` as the `html-report` artifact.