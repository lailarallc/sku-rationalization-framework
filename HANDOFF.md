# SKU Rationalization Framework — Handoff Log

Session-by-session state. Updated by /log mid-session and /wrap at
session end.

For durable choices, see DECISIONS.md.
For the current work arc, see PLAN.md.
For things that didn't work, see FAILURES.md.

---

## 2026-12-16 (/improve batch): improvement pass

**Branch:** `claude/improve-2026-12-16`, worktree `C:\Users\mssha\projects\published\sku-rationalization-framework-improve-2026-12-16`. Local commits only; not pushed (push to main deploys).

**Did:**
- `.gitattributes` checks out `data/cinderhaven_scored.json` with LF; the golden sha test now passes on Windows (closes 2026-12-03 Next #3).
- app.js draws the table and wires controls before the charts; `renderCharts()` shows a chart-only notice when Plotly is missing or throws (closes 2026-12-07 open item). Checked in a browser.
- README quick start copies the data and methodology into `app/` (a fresh clone 404'd); deployment line says Cloudflare Pages.
- client_mode preflight warns on `loaded_margin_pct` > 1.0 and `cannibalization_risk` outside 0..1; 3 new tests.
- client-mode CI installs from `lailarallc/lailara-engagement`; the missing-token hint no longer says to set a repo-level secret.
- Tests: 103 passed / 1 failed at baseline (golden hash, CRLF) → 107 passed.

**Needs you:**
1. `sku-rationalization-framework.fly.dev` is still up and serves the retired v1 snapshot (19 kill, "fix_or_kill"). Recommend: destroy the Fly app, then delete Dockerfile, fly.toml, nginx.conf in a follow-up commit.
2. Client mode scores clients against Cinderhaven's thresholds (2026-09-23 audit critical). Recommend: calibrate from the client's own percentiles before any paid engagement; methodology ruling is yours.
3. `reference/` canon copy still lacks the six retired phrases (2026-12-03 Next #2). Recommend: run `scripts/refresh_canonical.py` at the next canon refresh.
4. Velocity and cannibalization thresholds in constants.py are the 2026-06-28 replica values; the next calibrate.py run will move labels. Recommend: leave until you decide to rescore.

**Next:** Review and merge the branch (merge deploys to Cloudflare Pages). Watch the client-mode CI job on the PR: the URL change can only be verified there. Re-record the SKU video (still open from 2026-12-03).

---

## 2026-12-07 16:47 (wrap): Prompt B wording and display fixes

**Started from:** Prompt B, job 5: Plotly loaded from cdn.plot.ly; when blocked, the charts and the table were empty.

**Did:** PR #2 (`pb/narrow-375`), merged by the owner. Vendored `plotly-2.27.0.min.js` at `app/js/vendor/` (SHA-384 matches the existing SRI hash, MIT header intact) and added `app/js/vendor/** -text` to `.gitattributes` so autocrlf cannot break the hash. With every offsite request aborted, all 4 charts and the 50-row table render.

**State:** Merged to main.

**Next:** Open: the minified file references `plotly.min.js.LICENSE.txt`, not vendored; `init()` still draws charts before the table, so a Plotly failure still blanks the table. Remove worktree `sku-rationalization-framework-pb-375` and delete the merged branch.

## 2026-12-03 (wrap): Score rebuilt and live; site and canon match it

**Started from:** the five-measure score, which called 19 of 50 SKUs "kill".

**Did:**
- Rebuilt the score, renamed the one-flag label to Review, and set the 30-store minimum (`79836e6`, `4fb2030`, `16e4b5b`; DECISIONS 2026-12-02). Labels: 2 kill, 22 review, 18 maintain, 8 double down.
- Brought the project brief up to date (`77bed7c`).
- Updated the lailara-website pages and took the old video down (`abe364f`). Retired the old counts in the platform canon (`8c76aa3`). Updated the-ten-decisions' canon copy (`57a809f`).

**State:** Live. All GitHub checks passed in the four repos. On this Windows machine the golden test fails because of line endings (FAILURES 2026-12-03). No database touched.

**Next:**
1. Re-record the SKU video.
2. This repo's canon copy does not hold the six retired phrases yet. The drift check passes with them (tested); vendor them on the next canon refresh.
3. Give `data/cinderhaven_scored.json` `eol=lf` in `.gitattributes`, so the golden test passes on Windows. Check the other hashed files at the same time.

---

## 2026-06-29 — Live-site audit: 4 findings fixed

**Started from:** User audited https://sku.lailarallc.com against the repo, filed 4 findings.

**Did:**
- **Finding 1 (blocker):** Stale quadrant counts — README.md, HANDOFF.md, and test_canonical_regression.py all said "22 fix_or_kill, 7 maintain, 2 double_down" but data shows 14/16/1. Fixed all instances. Rewrote 3 cannibalization tests in test_dimensions.py to match recalibrated CANNIBAL_P50=0.0.
- **Finding 2:** Added methodology footer link in index.html → `../docs/scoring_methodology.md`. Styled in lailara.css.
- **Finding 3:** Replaced static single-weight font files with variable woff2 (Playfair Display v40, Source Sans 3 v19). Faux-bold eliminated.
- **Finding 4:** README test count updated from "80 (38+16=54)" to "92 (37+26+16+13)".
- CSS token audit: all :root tokens and inline Plotly hex values verified against Lailara Design System v2. No deviations.
- 92 tests passing.

**State:** All 4 findings resolved. Tests green. Uncommitted — user has not requested a commit.

**Next:** Commit and deploy. Cross-link demo from Velocity Decision Tool portfolio page (still deferred).

---

## 2026-06-01 — First post-v1.0 /improve audit

**Started from:** V1 complete, tagged, pushed. First `/improve` session.

**Did:** Full 7-category audit + security review. Fixed all 10 findings: requirements.txt, shared db.py module, 6 new JSON contract tests (80 total), esc() helper in app.js, SRI hash on Plotly CDN, PLAN.md tasks marked complete, portfolio brief moved to docs/, .gitignore hardened, CLAUDE.md stack section filled in.

**State:** V1 fully audited. 80 tests passing. Clean, pushed.

**Next:** Cross-link demo from Velocity Decision Tool portfolio page (one deferred item since v1.0).

---

## 2026-06-01 09:57

**What changed:** First post-v1.0 /improve audit — all 10 findings resolved, 80 tests passing.

**Why:** First health check after v1.0 release. Audit found no tests/lockfile/stale docs/security gaps; all fixed in one pass.

**State:** All green. requirements.txt exists, shared db.py module, SRI on Plotly CDN, esc() in app.js, 80 tests passing, repo pushed.

**Next:** /wrap to close the session, then tag v1.1.

---

## 2026-05-28 — Code review completion, CSS token audit, compound

**Started from:** V1 complete and tagged v1.0. `/ce:review` pipeline had returned all 8 agent results.

**Did:**
- Completed `/ce:review` synthesis — 9 findings resolved. 7 safe_auto applied (type annotations, SQL precision, scatter event guard, chart color fixes, font tokens). 2 manual fixes approved: 80ms debounce on weight sliders (F06), zero-SKU empty states for bar chart / dimension charts / table (F07).
- Full CSS token audit against `LAILARA_DESIGN_SYSTEM.md` — found and fixed 5 deviations in `lailara.css`: removed invented `--canvas-hover`, corrected badge hex values to `--chicago-95: #e8eaf4` and `--red-95: #fce8e7`, replaced inline rgba with `var(--card-border)`, fixed print `#333` → `var(--text-primary)`, mobile border-radius `4px` → `2px`.
- Pushed all commits to GitHub.
- `/ce:compound` Full mode — produced `docs/solutions/conventions/css-design-token-drift-2026-05-28.md`.

**State:** V1 complete. All code review findings resolved. CSS tokens fully compliant. Main branch clean, pushed, demo live.

**Next:** Cross-link demo from Velocity Decision Tool portfolio page (deferred).

---

## 2026-05-28 — Demo UI overhaul: dimension charts, bucket filter, design system fixes

**Started from:** v1.0 tagged, all Heavy-tier steps done. Cross-link from Velocity Decision Tool deferred.

**Did:**
- Replaced scatter plot with 5 scrollable horizontal bar charts (one per dimension)
- Added bucket filter bar (All SKUs / Double Down / Maintain / Fix or Kill / Kill)
- Fixed Plotly tooltip `&mdash;` entity rendering as literal text — use `—` directly
- Changed Fix or Kill color to Singapore-55 (`#ee8a2a`) — correct Lailara warning signal
- Updated `active/CLAUDE.md`: fixed wrong design system repo path, added Singapore / Tokyo / New York color families that were missing

**State:** Demo live. Committed (81012ab). 7 commits ahead of origin/main (unpushed).

**Next:** Push the 7 unpushed commits, then cross-link demo from Velocity Decision Tool portfolio page.

---

## 2026-05-28 — Code review, QA, and compound complete

**Started from:** V1 shipped. Running remaining Heavy-tier steps.

**Did:**
- U8: `/ce:review` — 18 findings resolved across Python scoring stack and demo tool. Key changes: self-hosted fonts (CDN removed), LEFT JOIN defensive architecture (INNER JOINs would silently drop any SKU with NULL dimension data), SQL Q3 threshold bug fixed (P10→P25 boundary), `calibrate.py` now syncs SQL thresholds, scatter chart re-renders on filter/weight changes, all-zeros slider snap-back, scoreColor split into two functions. 74 tests passing.
- `/qa` — All interactions verified in browser: quadrant filter toggle, combined filters, detail card open/close, weight slider normalization, all-zeros snap-back, reset button, scatter re-render on filter, bar re-rank on weight change. Zero console errors.
- U9: `/ce:compound` — Full-mode compound with session history. Solution doc created at `docs/solutions/logic-errors/inner-join-silent-sku-exclusion-2026-05-28.md`. Documents the INNER JOIN silent-exclusion bug, Python None-handling architecture, prevention checklist. Reviewed by Kieran Python + code simplicity agents — P0/P1 accuracy fixes applied. `CLAUDE.md` updated to surface `docs/solutions/` to future agents.

- Tagged v1.0. Corrected project brief error: Cinderhaven platform has 50 SKUs (not 90). Updated CLAUDE.md and solution doc example numbers to match reality — the INNER JOIN fix was a defensive/latent-bug fix, not a recovery from actual data loss.

**State:** V1 complete. All Heavy-tier steps done. Tagged v1.0.

**Next:**
- Cross-link from Velocity Decision Tool portfolio page (deferred per prior decision)

---

## 2026-05-28 — V1 complete and live

**Started from:** Foundation commit. All gates passed (/clarify, /office-hours, /plan-ceo-review, /plan-eng-review, /ce:brainstorm, /ce:plan). /ce:work executed all 7 implementation units in this session.

**Did:**
- U1: Confirmed proxy cannibalization method (DiD not feasible — all SKUs authorized same 6-month window). Confirmed static HTML + Plotly.js over Streamlit.
- U2–U3: Three dbt intermediate models in cinderhaven-data-platform repo — `int_loaded_contribution_by_sku`, `int_shelf_space_cost_by_sku`, `int_cannibalization_pairs`. All 15 schema tests passing.
- U4: `scripts/calibrate.py` — queries Cinderhaven Postgres, writes percentile thresholds to `src/scoring/constants.py`. Thresholds calibrated from actual data.
- U5: Scoring engine — 5 pure scoring functions, quadrant assignment, engine assembler, `run_scoring.py` CLI. 54 unit tests passing. Result: 19 kill, 14 fix_or_kill, 16 maintain, 1 double_down.
- U6: Demo tool live at https://sku.lailarallc.com — ranked bar chart, scatter, 5 weight sliders, click-to-pin detail card, filters. Lailara Design System v2.
- U7: `sql/diagnostic_queries.sql` (6 queries), `docs/scoring_methodology.md`, README updated. Pricing removed from all public content.

**State:** V1 shipped. Repo public at https://github.com/MsShawnP/sku-rationalization-framework. GitHub Pages live.

**Next (Heavy tier — remaining steps):**
- `/ce:review` — code review of scoring engine + demo tool
- `/qa` — walk through demo as a client would
- `/ce:compound` — extract learnings into docs/solutions/
- Final ship: tag v1.0, mark PLAN.md arc complete
- Deferred: cross-link from Velocity Decision Tool portfolio page

---

## 2026-05-28 — Project initialized

**Started from:** New project setup via /new-project.

**Did:** Created repo, set up CLAUDE.md/DECISIONS.md/HANDOFF.md/PLAN.md/
FAILURES.md, configured GitHub remote (public), tagged v0.1-foundation.
Project brief is at portfolio_project_brief_sku_rationalization.md.

**State:** Foundation in place. Stack TBD — to be determined during /clarify.
Ready to run /clarify to scope the work.

**Next:** Run /clarify, then /office-hours, /plan-ceo-review, /plan-eng-review
(Heavy tier — full 11-step workflow).

---

## 2026-12-17 19:10

**What changed:** `run_scoring.py` and `scripts/calibrate.py` now load secrets from this repo's gitignored `.env` (PR #9).

**Why:** Secrets come from the repo's own `.env`, never from Windows variables (global CLAUDE.md, 2026-12-17). CI and live apps keep their own secrets.

**State:** The cinderhaven-db superuser password was rotated today and this repo's `.env` holds the new one; one script was proven to connect from `.env` alone.

**Next:** Nothing open from this change.

---

## 2026-12-17 23:05

**What changed:** prod_guard re-vendored to the current fleet-ops master (sha256 d0e34af6431a), PR #11.

**Why:** The old copy misread some connection forms, so a target pointing at a production tunnel could pass.

**State:** The copy matches the master byte for byte; CI on main is green. No other file changed.

**Next:** Nothing open from this change.

---

## 2026-12-20 20:15

**What changed:** Destroyed the retired Fly app sku-rationalization-framework (served the v1 snapshot)

**Why:** OPEN-ITEMS #3, owner ruling. Checked first: no link from the 184 sitemap pages, local repos or GitHub code search; sku.lailarallc.com is Cloudflare Pages.

**State:** fly.dev no longer answers; sku.lailarallc.com 200. Dockerfile, fly.toml and nginx.conf still in the repo.

**Next:** Delete Dockerfile, fly.toml and nginx.conf (dead now).

---

## 2026-12-21 12:30

**What changed:** `permissions: contents: read` in every workflow that lacked it.

**Why:** OPEN-ITEMS #75. The code scan asks each workflow to say how little access its token needs.

**State:** Workflow files only; no app code or figure changed.

**Next:** Nothing open from this change.

---

## 2026-12-23 23:07

**What changed:** Voice v3 replaces the Economist style bullet.

**Why:** Shawn approved voice v3 on 2026-12-23; it replaces the Economist voice.

**State:** `CLAUDE.md` only; no code or figure changed.

**Next:** Nothing open from this change.

---
