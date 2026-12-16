# SKU Rationalization Framework — Current Work Plan

The current arc of work. Updated when the arc changes, not every
session. For session-by-session state, see HANDOFF.md.

---

## Goal — 2026-05-28

Ship a multi-dimensional SKU rationalization framework: a polished demo/visualization tool (Cinderhaven 50-SKU data), SQL diagnostic queries, and a scoring methodology doc.

## Why this arc, why now

Expands the most-asked-about module in the Velocity Decision Tool into a standalone framework. Highest-leverage margin play at $10M–$30M and the clearest foot-in-the-door consulting offer in the portfolio ($15K–$25K SKU Portfolio Audit).

## Business question this arc answers

Which SKUs should this brand kill, fix, maintain, or double down on — and what does each decision cost or save per year?

## Architecture decisions (resolve before building)

**Data portability:** The demo tool is publicly hosted but the Cinderhaven platform is local/self-hosted Postgres. The demo tool reads from a static scored snapshot (JSON or CSV), not a live query. Workflow: run dbt models + scoring engine locally → export scored output → commit to repo → demo tool reads static file.

**Demo tool:** Decide between static HTML + Plotly.js (higher visual quality, full Lailara design system control, hosted on GitHub Pages/Netlify) vs. Streamlit (faster build, limited CSS control). Visual quality is the stated priority — lean static HTML. Log decision in DECISIONS.md before Task 1.

## Tasks

Work in vertical slices — one deliverable end-to-end before moving to the next.

### 0a. Spike: cannibalization data feasibility (one session)
- [x] Query Cinderhaven platform for store-level velocity with variant launch dates
- [x] Determine: does the data support rigorous cross-elasticity (store-level, pre/post variant launch, controlled for seasonality)?
- [x] Decision: rigorous method, proxy method, or both? Log outcome in DECISIONS.md before building `int_cannibalization_pairs`

### 0b. Architecture decision: demo tool choice
- [x] Evaluate static HTML + Plotly.js vs. Streamlit for visual quality and Lailara design system fit
- [x] Log decision in DECISIONS.md
- [x] Confirm data output format for scoring engine (JSON or CSV snapshot)

### 1. Data layer (Cinderhaven platform repo — prerequisite)
- [x] Add `int_loaded_contribution_by_sku` dbt model to Cinderhaven platform
- [x] Add `int_shelf_space_cost_by_sku` dbt model to Cinderhaven platform
- [x] Add `int_cannibalization_pairs` dbt model to Cinderhaven platform (method determined by spike in 0a)

### 2. Scoring engine
- [x] Define 10 test SKUs with hand-verified expected quadrant assignments (test fixtures first)
- [x] Implement 5-dimension scoring matrix (velocity, contribution margin, shelf-space cost, production complexity, cannibalization risk), each scored 1–5
- [x] Implement quadrant assignment logic (double down / maintain / fix or kill / kill)
- [x] Produce scored output for all 50 Cinderhaven SKUs
- [x] Export scored output as static JSON/CSV snapshot for demo tool
- [x] Tests: verify quadrant assignments match expected results for test fixtures

### 3. Demo/visualization tool
- [x] Build in chosen tool (static HTML + Plotly.js)
- [x] Five dimension bar charts, bucket filter, weighted composite ranking
- [x] Click-to-pin detail card with per-dimension scores
- [x] Lailara design system applied throughout
- [x] Deploy to public URL (GitHub Pages)

### 4. SQL diagnostic queries + methodology doc
- [x] SQL queries for each scoring dimension (velocity ranking, loaded contribution, shelf-space cost, cannibalization detection)
- [x] Methodology doc: how each dimension is scored and weighted, data sources, cannibalization method and its limitations
- [x] Link from demo tool footer and repo README

### 5. Case-pack COGS fix rescore (added 2026-09-28)
Platform `int_loaded_contribution_by_sku` multiplied units by case_pack_qty (fixed in platform 4e9f37a), so every loaded margin read -246% to -934% and the margin score ranked SKUs by case pack.
- [x] Rebuild the view on production: `dbt build --select "int_loaded_contribution_by_sku+"` (runs assert_sku_loaded_margin_in_band; stop if it fails) — 2026-09-28, 8/8 tests passed
- [x] `python scripts\calibrate.py`; stop and show the diff if any threshold other than margin moves — velocity, shelf and cannibalization thresholds drifted (prod vs the local replica used on 2026-06-28); kept margin thresholds only
- [x] Rescore; remove the strict xfail on `test_margin_thresholds_in_plausible_band_when_calibrated`; re-baseline the golden hash and quadrant-count tests — scored offline instead of `run_scoring.py` so only margin changed: new loaded margins read from prod, every other raw value from the previously committed JSON
- [x] Copy sweep, final copy written in chat (applied 2026-09-28, one local commit per repo; not pushed): app/index.html "all margins negative" (lines 43, 135, 199), docs/scoring_methodology.md, README counts, dimensions.py docstring, website SKU audit + Ten Decisions pages, blog posts, canonical "19 of 50"
- [x] Push only after the copy sweep (push to main deploys) — done; superseded by the 2026-12-02 rescore, live site serves scoring v2 (checked 2026-12-16)

## Out of scope for this arc

- Excel financial model (deferred — potential engagement deliverable)
- Case study HTML + PDF report (deferred — decision pending)
- Upload-your-own-data interactivity (v2)
- New product launch recommendations
- Retailer-by-retailer assortment optimization
- Pricing optimization
- Delisting execution support

## Entry point

The demo tool is hosted as a standalone public URL (GitHub Pages, Netlify, or Streamlit Community Cloud depending on tool choice) and cross-linked from the Velocity Decision Tool portfolio page. SQL queries and methodology doc are in the repo README, linked from the demo tool footer.

## Definition of done for this arc

- [x] Cannibalization data feasibility confirmed (spike complete, decision logged)
- [x] Demo tool choice logged in DECISIONS.md
- [x] Scoring engine produces correct quadrant assignments for all 50 Cinderhaven SKUs
- [x] Demo tool is visually polished (Lailara design system), shows dimension charts + bucket filter + detail card
- [x] Demo tool is accessible at a public URL (GitHub Pages)
- [x] SQL queries runnable against Cinderhaven platform
- [x] Methodology doc in repo, linked from demo tool
- [ ] Demo tool cross-linked from Velocity Decision Tool portfolio page (deferred)

---

## Improvement arc — 2026-12-16

**Goal:** Improvement pass: close the open HANDOFF items (Windows golden hash, table blanked by chart failure), fix docs that no longer match the repo, and guard client mode against a percent-entered margin.

**Why this arc, why now:** Scheduled /improve batch (owner: no questions). Open items from HANDOFF 2026-12-03 and 2026-12-07, FAILURES 2026-12-03/2026-12-07, and the 2026-09-23 audit. Audit found: golden test fails on Windows checkouts; a Plotly failure empties the SKU table; README quick start 404s from a fresh clone and names Fly.io as the deploy; client mode accepts margin in percent silently; client-mode CI used the pre-transfer repo URL and told readers to set a repo-level secret.

**Tasks:**
- [x] `.gitattributes`: `data/cinderhaven_scored.json text eol=lf` (b5b71be)
- [x] app.js: table and controls before charts; `renderCharts()` catches missing or failing Plotly (539b9e7, 697f09a)
- [x] README quick start stages data into `app/`; deployment line names Cloudflare Pages (7b36e3f)
- [x] client_mode preflight warns on margin > 1.0 and cannibalization outside 0..1, with tests (9681cd1, f6502a3)
- [x] client-mode.yml: lailarallc repo URL, v0.2.2 notes, org-secret hint (f21f7ed)

**Out of scope (deferred, with reason):**
- Retire the stale Fly app and remove Dockerfile/fly.toml/nginx.conf — production/account action, owner's call (Needs you in HANDOFF).
- Per-client threshold calibration in client mode — methodology ruling, owner's call.
- Vendor the six retired phrases into `reference/` canon — vendored canon file, owner-class; do on the next canon refresh.
- Recalibrate velocity/cannibalization thresholds (still the 2026-06-28 replica values) — moves first-order figures.
- Vendor `plotly.min.js.LICENSE.txt` — the MIT header is intact in the minified file; low value.
- Return structured warning detail (column, rows) from `client_mode.run` — lailara_engagement exposes only the count on a passing run; needs a lib change at the source repo.

**Definition of done:** `python -m pytest tests/` passes on a Windows checkout (107 passed); with Plotly removed or throwing, the page still shows all table rows and a chart-only notice; README steps serve the demo from a fresh clone; a client file with margin 45 produces one preflight warning.

---

## Arc history

### 2026-05-28 — Code review, CSS audit, compound (arc complete)
- Outcome: `/ce:review` 9 findings resolved (debounce, empty states, CSS tokens, chart colors). Full CSS token audit — 5 deviations corrected against `LAILARA_DESIGN_SYSTEM.md`. `/ce:compound` solution doc: `docs/solutions/conventions/css-design-token-drift-2026-05-28.md`. All pushed.
- Deferred (1 item): cross-link demo from Velocity Decision Tool portfolio page

### 2026-05-28 — Heavy-tier workflow complete (pending v1.0 tag)
- Outcome: /ce:review (18 findings, LEFT JOIN architecture, SQL threshold fix, font self-hosting), /qa (all interactions pass, zero errors), /ce:compound (logic-error solution doc written)
- Next: git tag v1.0, cross-link from Velocity Decision Tool (deferred)

### 2026-05-28 — V1 implementation
- Outcome: U1–U7 complete — calibration, scoring engine, demo tool, SQL queries, methodology doc
- Live: https://sku.lailarallc.com

### 2026-05-28 — Foundation
- Outcome: Repo scaffolded, state files created, GitHub remote created, /clarify + gates complete
- Tag: v0.1-foundation

---

## Improvement history

<!-- Entries are added by /improve — don't delete this section -->

### 2026-06-01 — Improvement pass (first post-v1.0 audit)
- **Trigger:** User-initiated — first /improve session after v1.0 release
- **What was reviewed:** Code quality, tests, dependencies, documentation, security, git hygiene
- **What was fixed:**
  - Created `requirements.txt` with pinned versions (psycopg2-binary, pytest)
  - Updated README test count (54 → 80), pip install instruction to use requirements.txt
  - Marked all PLAN.md tasks complete; updated Definition of Done to reflect actual V1 deliverables
  - Extracted shared `src/scoring/db.py` module (load_env + connect); removed duplication from run_scoring.py and calibrate.py; improved POSTGRES_PASSWORD error message
  - Added `TestScoreSkuJsonOutputContract` (6 tests) validating value types and JSON serializability
  - Added `esc()` helper to app.js; applied to all data-derived innerHTML insertions
  - Added SRI hash to Plotly CDN script tag in index.html
  - Moved portfolio brief from root to `docs/`; updated CLAUDE.md reference
  - Added `*.pem`, `*.token`, `token.*` to .gitignore
  - Fixed CLAUDE.md stack section (was "TBD")
- **Deferred:** Nothing — all Critical, Important, and Nice-to-Have items resolved
- **Next review:** 2026-07-01

### 2026-06-29 — Live-site audit (user-initiated, 4 findings)
- **Trigger:** User audited https://sku.lailarallc.com against the repo and filed 4 findings
- **What was reviewed:** Data consistency (quadrant counts), navigation (methodology link), typography (font weights), documentation (test counts)
- **What was fixed:**
  - Stale quadrant counts in README.md, HANDOFF.md, test_canonical_regression.py — all now match source of truth (19 kill, 14 fix_or_kill, 16 maintain, 1 double_down)
  - Rewrote 3 cannibalization threshold tests in test_dimensions.py to match recalibrated CANNIBAL_P50=0.0 (net: 37 tests, was 38)
  - Added methodology footer link in index.html pointing to docs/scoring_methodology.md
  - Replaced static single-weight font files with Google Fonts variable woff2 (Playfair Display v40, Source Sans 3 v19) — eliminates faux-bold
  - Updated README test count to 92 with correct per-file breakdown
  - CSS token audit: all :root tokens and inline Plotly hex values verified against Lailara Design System v2 — no deviations
- **Deferred:** Nothing
- **Next review:** 2026-07-29

### 2026-09-23 — Audit (health check only)
- **Findings:** 1 critical, 6 important, 4 nice-to-have
- **Top concerns:** Client mode scores client portfolios against Cinderhaven-calibrated thresholds (constants.py) with no per-client recalibration, so client quadrant deliverables are relative to the demo brand; loaded_margin_pct units are ambiguous (ratio vs %) for client input. Workflow state is stale: HANDOFF.md last entry 2026-06-29 despite the Aug client-mode/CI work, README says 92 tests (103 pass), and deploy docs disagree (Fly vs GitHub Pages vs Cloudflare Pages).
- **Action taken:** Audit only — no fixes this session
- **Next review:** 2026-12-22

### 2026-12-16 — Improvement pass
- **Trigger:** Scheduled review (/improve batch 2026-12-16, no-questions mode)
- **What was reviewed:** Workflow files, code (app.js, client_mode.py, scoring, run_scoring), tests, CI workflows, README/INPUT-SPEC, git hygiene, gitleaks over full history, live deploy target, `run_scoring.py --from-snapshot` reproduces the committed JSON byte for byte; ce-code-review (8 reviewers)
- **What was fixed:** LF checkout for the hashed snapshot; table renders before charts and survives a missing or failing Plotly; README local-run staging and deploy target; client-mode preflight range warnings (+3 tests); client-mode CI repo URL and secret hint
- **Deferred:** Stale Fly app (owner), per-client calibration (owner), canon refresh (owner), threshold recalibration (owner), Plotly LICENSE.txt, structured warning detail in client-mode result
- **Next review:** 2027-01-13
