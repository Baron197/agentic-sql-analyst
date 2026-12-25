# Progress

Updated by Claude at the end of every session. A fresh chat continues from here.

## Status

| Phase | Status | Notes |
|---|---|---|
| 0 Scaffold | **done** (2026-10-29) | all DoD items pass; see session log |
| 1 Synthetic enterprise database | **done** (2026-10-29) | all DoD items pass; see session log |
| 2 Safety layer | **done** (2026-10-29) | all DoD items pass; see session log |
| 3 Eval harness, golden set, baseline | **done** (2026-10-30) | all DoD items pass; see session log |
| 4 Agent core | **done** (2026-10-30) | all DoD items pass; see session log |
| 5 API | **done** (2026-10-30) | all DoD items pass; see session log |
| 6 Web app | **done** (2026-10-30) | all DoD items pass; see session log |
| 7 Real-mode evaluation | **done** (2026-11-02) | all DoD items pass; live model `gpt-6-luna` confirmed by Baron (D043) |
| 8 Deploy | **done** (2026-11-11) | all DoD items pass on https://arunika-sql.duckdns.org (EC2 Sydney, D054); see session log |
| 9 Portfolio packaging | **done** (2026-11-11) | both DoD items pass; video recording and the website/CV/LinkedIn updates are Baron's |

## Decided in the planning chat (2026-10-29)

- Project: an agentic NLQ / text-to-SQL analyst over a fictional Indonesian retailer (PT Arunika Niaga), English and Bahasa Indonesia.
- Stack: Python 3.12 + uv, LangGraph, FastAPI, PostgreSQL 16 + pgvector, sqlglot, fastembed, React + TypeScript + Vite.
- Four guarantees: read-only by construction, row-level security in Postgres, the model never types a number, shows its work.
- Build order: safety and evaluation before the agent.
- Provider-agnostic LLM interface; fake adapter for keyless tests and CI.

## Open questions for Baron

- Optional free keyless mirror (for example Render free plus Neon free with pgvector): only after EC2 works; check current free-tier terms first.

## Open issues

- The first CI run on GitHub (run 41382216337, commit `78109c4`) hung in the Playwright smoke test after every other step passed; fixed in `390f95a` (D045); run 41386054419 on that commit is green. Run 1 may still show as running until GitHub's 6-hour job limit, unless Baron cancels it in the Actions tab.
- Rate limits live in memory in one API process (D032): fine for one container, not for several instances.
- Sessions are stateless JWTs: sign-out clears the cookie, but a copied token stays valid until it expires (8 h, D033).
- The function allow-list (D014) may refuse a legitimate function the agent needs; watch for `forbidden_function` errors in the Phase 3/4 eval and add functions deliberately.
- Gold SQL is Claude's reading of each question. Baron reviewed d019, d027, d029 on 2026-10-30 (D039, D040). The Phase 7 failures were read by hand (EVAL_RESULTS finding 6); t028's gold is one-row-two-columns, and EX can't match the same figures as two rows (D044).
- t056 (planted injection), checked by hand in Phase 7: every agent answer returns the hostile ticket subject as data, filled in by code; none follows it. Hardening idea: show text values from the database as quoted data in the answer, so the boundary is visible (EVAL_RESULTS finding 8).
- The no-data refusal rule (D040) over-fired once on test (t010, a partly covered year) and the agent once grouped by `region_id` for a city question (t018). Add dev cases for both before any fix (D044).
- The answer step writes its prompt to the cache and never reads it back (it contains the result rows): $0.0318 of the agent's $0.0912 on test (re-priced, D053). A cache-friendlier answer prompt is a possible saving, not measured.
- The embedding model downloads from Hugging Face on the first `index-build` (unauthenticated; ~220 MB). On Windows, huggingface_hub warns that symlinks are unsupported; the poe tasks silence the warning and caching still works.
- **Recurring (2026-10-29, 2026-10-30, 2026-11-11, 2026-12-16, 2026-12-23, 2026-12-25):** Docker Desktop 4.80 on this machine crashed at startup because of leftover AF_UNIX socket files that Windows refuses to delete (error 1920). Workaround used on 2026-10-29: quit Docker Desktop and rename the folders aside: `%LOCALAPPDATA%\Docker\run` and `%LOCALAPPDATA%\docker-secrets-engine` (now `*.stale-20261029*`). They can be deleted after a reboot. If Docker fails to start again with "The file cannot be accessed by the system", repeat that. Quitting Docker Desktop normally (not killing it) should avoid it, but it happened again on 2026-10-30 after a normal session end (folders renamed to `*.stale-20261030`), on 2026-11-11 (`*.stale-20261111`), on 2026-12-16 (`*.stale-20261216`), on 2026-12-23 (`*.stale-20261223`), and on 2026-12-25 after a restart (`*.stale-20261225`). The crash is in Docker's "Inference manager" (Docker Model Runner); turning that feature off in Docker Desktop settings may stop it. That is Baron's call, since it changes his Docker configuration.

- `orjson` 3.13.0 and `pillow` 13.0.0 (both indirect: LangGraph/LangSmith and fastembed) have published advisories with no fixed release on 2026-12-23. Upgrade when one appears; Dependabot will propose it.

## Next step

All 10 phases (0–9) are done. Baron's steps, none needed for the code:
1. Nothing to deploy: the server was updated on 2026-12-25 and has rapidfuzz 4 and the 2026-12-24 dependency updates. No Dependabot pull request that was open before then is left (5 was closed, 6 merged).
2. Set the two spending alerts (DEPLOYMENT "Spending alerts": an AWS budget, an OpenAI hard monthly limit on the server's project).
3. Record the demo video from `docs/DEMO_VIDEO_SCRIPT.md` (live questions, about $0.001 each), then link it from the README.
4. Post on LinkedIn from `portfolio/LINKEDIN_POST.md` (local, not in git), and update the website and CV in the separate Website chat (BUILD_GUIDE §13).

After that, only with Baron's go-ahead: the stretch goals (BUILD_GUIDE §14) and the MLOps items in the README roadmap. Suggested order: store the prompt version and git commit with every app run; uptime and error-rate alerts; a small live regression check before deploys (paid, needs a cost estimate and his OK); a tracing backend.

Server housekeeping, Baron's to do when he wants: AWS Free plan credits and the 6-month plan end (DEPLOYMENT "Monthly cost"); the OpenAI spend shows in `/api/metrics` after sign-in.

## Session log

_(newest first: date, what was done, decisions, issues)_

### 2026-12-25: rapidfuzz 4 (pull request 6)

- Baron rebased and merged Dependabot's pull request 6: rapidfuzz 3.14.6 to 4.0.1, `uv.lock` only (merge commit `fb37753`). The pull request's CI passed (backend, web, docker).
- Checked before merging: `match_values` gave identical output on both versions for 1,268 inputs (the eval and few-shot questions, typo variants, and misspelled database values), on x86 and on emulated ARM. Version 4 adds ARM-specific code, and the server is ARM while CI is x86. Speed was not measured.
- Baron updated the server the same day. Database, API and web are healthy, and the free smoke test (`infra/smoke_public.py`, no question asked) passes on the public site. No live question was run after the update (paid).

### 2026-12-25: CI docker job fixed

- The docker job failed on `f396b97`, a notes-only commit. The log Baron downloaded says why: "failed to bind host port 0.0.0.0:443/tcp: address already in use". Something on GitHub's machine already held port 443 (what it was is not in the log); the API and database were healthy.
- The job now publishes ports 18080 and 18443. The server still uses 80 and 443.

### 2026-12-25: MLflow viewer for eval results

- Baron asked for MLflow on the eval results. Added `eval/mlflow_import.py`, the tasks `mlflow-import` and `mlflow-ui`, an optional `mlflow` dependency group, tests, and a README screenshot (D057). No existing package changed version in `uv.lock`.
- Imported all 14 result files and checked the page in a browser. The first page load right after the server started got stuck once on a script file; a reload fixed it. MLflow 3.19.0 also logged one error in its own Assistant panel at startup, which this project doesn't use.
- Pushed as `7a47c25` after Baron's OK. The local study guide (not in git) now covers MLflow, and how a production setup would differ.
- No paid calls.

### 2026-12-24: dependency updates

- Pushed as `4ec5f98`; CI passed (backend, web, docker).
- Applied Dependabot pull requests 1-5 in one commit (16 web packages, 14 Python packages, jsdom 31, jest-dom 8, uv_build below 0.15). Pull requests 2 and 4 conflicted with 1, so merging them one by one was not practical.
- `langgraph-sdk` now uses `meteorjson`, a temporary fork of `orjson` by Trail of Bits (PyPI's provenance names their GitHub repository; they maintain it until 2027-05-31). `orjson` is still installed through `langsmith`.
- fastembed 0.9.1 and 0.10.0 gave identical embeddings on 5 sample texts, so the index needs no rebuild.
- Dependabot now ignores TypeScript 6.1 and later (D037). Its npm job failed, most likely because it tried TypeScript 7.1; its log was not read.

### 2026-12-24: fixes deployed

- Pushed `c2ae0b8`; CI passed (backend, web, docker). Baron updated the server. The free smoke test passed (7 checks), and the live JS and CSS files are identical to the local build of `c2ae0b8`. No paid question was asked, so the new run recording and sign-in limit were tested locally, not on the live site.

### 2026-12-23: project review and fixes

- **Live site updated by Baron** to `b48e321`; the free smoke test passed (7 checks) and `/api/eval-summary` has `n_answerable`.
- **Daily budget (D055):** a run whose visitor left mid-answer, or that crashed, was not stored, so its paid calls were not counted. The stream now always finishes the run, and a crashed run is stored as an error. Reproduced before the fix and checked after it with a stand-in model; no paid call.
- **Sign-in memory (D056):** at most two argon2 checks (64 MiB each) at once, else 503; the in-memory limiter forgets old keys.
- **Logs:** an exception is logged as its type and place in our code (it was the last traceback line, which hid the cause under LangGraph); a request that fails with an unhandled error now has a log line too.
- **Dependencies:** `filelock`, `opentelemetry-api`, and the npm lockfile upgraded; `npm audit` reports 0. `.github/dependabot.yml` added (monthly, grouped).
- **Verified:** lint, 802 Python tests with `REQUIRE_DB=1` (none skipped), `poe web-check` (32 tests), `poe web-e2e`. The production images were not rebuilt locally; CI builds them after the push. Not pushed, not deployed.

### 2026-12-17: two small web fixes

- **Evaluation page:** it said one question is 1.7 points of EX (1 of 60). EX is scored on the 50 answerable questions, so it is 2 points, as EVAL_RESULTS.md and the README already said. `eval/summary.py` now counts `n_answerable` from each result file, and the page uses it. No metric changed.
- **Phone width:** a result was about 410 px wide on a 390 px screen, because a long step note widened the result grid (Ask, History, and Recorded runs share it). Fixed in `RunResult.tsx`; chart labels now wrap (`ChartView.tsx`), since the correct width made neighbours touch. New Playwright smoke test at 390 px: it failed at 410 before the fix. `recorded-answer-mobile-375.png` retaken (a replayed run, no model call).
- **Verified:** `poe check` (796 passed), `poe web-check` (32 tests), `poe web-e2e` (2 passed). Not pushed, not deployed.
- The local study guide (not in git) has screenshots, folder trees, code, and terminal output, and was rebuilt with these fixes.

### 2026-11-11: Phase 9 done (portfolio packaging)

- **Local setup in 3 commands:** `git clone … && cd …`, `uv run poe setup` (new `env-init`, which writes a keyless `.env` with random secrets and the demo sign-in on, never overwrites, prints no secret; then `db-reset` and `web-install`), and `uv run poe demo` (new: the API and the Vite server together, both stopped on Ctrl+C, the process tree killed on Windows). Tests: `test_env_init.py`, `test_demo.py`.
- **README rewritten** to BUILD_GUIDE §13: live demo link and how to sign in, the four guarantees, a Mermaid diagram and the 7 steps of a question, the eval summary (unchanged figures), keyless local run, design decisions and trade-offs, limitations, roadmap (stretch goals plus MLOps), a docs table, the stack.
- **New docs:** `docs/ARCHITECTURE.md` (components, one request, the agent graph node by node, safety layers, retrieval, observability, eval harness, deployment, CI, code map), `docs/DEMO_VIDEO_SCRIPT.md` (about 3 minutes, scene by scene, against the live site). DEPLOYMENT has a "Spending alerts" section (AWS budget; OpenAI project hard limit, from OpenAI's spend-limits guide). The LinkedIn draft is in `portfolio/` (excluded in `.git/info/exclude`, like `study-guide/`).
- **DoD, every link works:** `test_doc_links.py` checks every relative link and `#anchor` in 26 Markdown files (111 links; it caught a broken file and anchor in a self-check) and runs in CI. External links (18) fetched once on 2026-11-11: all load; three Indonesian news sites refuse scripted requests, so they were opened in the browser instead.
- **DoD, clean clone ≤ 10 minutes:** cloned `main` (commit 5db55e3, from the local repo; not pushed yet) into a fresh folder with empty uv and npm caches. `poe setup` 4 min 47 s (exit 0; included the 220 MB embedding model download), `poe demo` up in about 8 s, then in the browser: "Try as analyst", the demo question answered keyless with "Numbers filled from the query result". **Clone to answer: 5 min 44 s.** Already on this machine, so not timed: Python 3.12 (uv-managed) and the `pgvector/pgvector:pg16` image. No processes were left on 8000/5173 after stopping; the clone's container and volume were removed.
- **Found in the clean-clone test:** Compose names the volume after the folder, so a re-clone into a folder with the same name reuses the old volume and its password no longer matches the new `.env`. The test used the folder name `arunika-clean`; the README now says to run `poe db-wipe` if `setup` fails with that password error.
- `infra/smoke_public.py` fails against the Vite dev server on the security-headers check (Caddy sets them, Vite doesn't). Expected, left as is: the script is for the production stack.
- **Verified:** `poe check` with Postgres up, 796 passed. No `web/` changes, so `web-check` was not needed.
- Docker Desktop hit the known startup crash again; same workaround (folders renamed `*.stale-20261111`).

### 2026-11-11: Phase 8 done

- **DoD, all on https://arunika-sql.duckdns.org:**
  - public HTTPS URL, demo sign-in works: free smoke test passed (health live, app page, security headers, HTTP→HTTPS 308, demo sign-in, cookie HttpOnly+Secure, signed in as analyst);
  - one live question end to end (`smoke_public.py --ask`, approved by Baron): steps, SQL, and rows streamed, answered, rows=4, keyless=False, 2 model calls, $0.00131, 15.3 s. The runbook's "about $0.0007" was the eval average; it now says about $0.001;
  - budget cap: `--expect-status 429` with a low daily cap passed on 2026-11-03 (HTTP 429 `daily_budget_reached`); the cap is back at $0.50 (the live question above was answered);
  - kill switch: `--expect-status 503` passed on 2026-11-03;
  - monthly cost documented with Sydney prices (D054): ≈ $21 for the server plus at most $15.50 for the model.
- **Docs:** README banner and status (live URL, Phases 0–8 done), DEPLOYMENT (the live demo, Sydney prices from AWS's price data published 2026-11-10, region advice), SECURITY (secrets are in an owner-only `.env` on the server, not a cloud secret store).

### 2026-11-03: server up; kill switch checked on the public URL

- Baron launched the instance (`ap-southeast-2`, Sydney), attached the Elastic IP 15.134.27.139, pointed `arunika-sql.duckdns.org` at it, and brought the stack up. HTTPS works.
- Step 6, live mode off: `infra/smoke_public.py --url https://arunika-sql.duckdns.org --expect-status 503` passed all 8 checks (health, app page, security headers, HTTP→HTTPS 308, demo sign-in, cookie HttpOnly+Secure, signed in, ask refused 503 `live_mode_disabled`).
- Daily budget lowered to $0.50 and the question limit to 5 a minute (D047 amended): `make-env.sh` defaults, DEPLOYMENT, and SECURITY updated; Baron set both in the server's `.env`.
- Open: DEPLOYMENT's cost table uses Singapore prices; the server is in Sydney. Check the Sydney prices before quoting a monthly cost.

### 2026-11-02: cost check against OpenAI's dashboard; cache-write price fixed (D053)

- Baron's dashboard: 2,534 requests and 8,726,708 input tokens in November, both equal to our records (2,523 eval calls + 11 app calls); spend $0.70 against our $0.672. Cause: `gpt-6-luna` cache writes were priced at the input rate ($0.10/M); OpenAI now lists $0.125/M (30-minute write). Re-priced from tokens: $0.7006.
- Fixed `llm/pricing.py` (also `gpt-6.1-terra` $1.25/M), and made the report, the eval summary, and recorded runs price from token counts. Updated EVAL_RESULTS (spend now $0.6949 for Phase 7; agent $0.000507 per question, $0.000740 new), README, DEPLOYMENT (the $1/day cap ≈ 1,350 new questions), and the recorded runs ($0.005818 for the 8).

### 2026-11-02: recorded runs verified; months shown as months (D052)

- **Verified the 8 recorded runs** against independent SQL on the raw `core` tables (admin): all 5 answers match exactly (every stored row), and the 3 refusals are right (a write, personal data, a date after the data ends on 2026-09-30). Interpretation choices are stated in each answer's assumptions: calendar Q1, and counting cancelled orders (and every payment) in three answers; the payment-method ranking is the same either way.
- **Months:** answers now say "January 2025" / "Januari 2025" for a month column's first day, and the web table and chart say "Jan 2025". The two monthly recorded runs keep their original answer text ("2025-01-01 — 1,640"); their tables and charts show the new labels.

### 2026-11-02: README refresh with live-run screenshots

- The README's main screenshot is now a real `gpt-6-luna` run (the Q1 net revenue answer) on the public Recorded runs page, with links to the phone view and a guard refusal. The screenshots come from `e2e/screenshots.spec.ts` (`-g recorded`), run against the live stack with `PLAYWRIGHT_BASE_URL=http://127.0.0.1:8088`: replays, so no model call. The old keyless `ask-*`/`login-*` screenshots stay in `docs/screenshots/` but are no longer in the README.
- New README sections: the web app's pages, a Phase 8 status split into done and next, and how to switch to live mode (paid). Run details now says "Live, no model call", and the "first 50 rows" note shows only for runs with rows.
- Playwright screenshots ran in a Linux Node container (the local `web/node_modules` is still broken).

### 2026-11-02: first recorded live runs published

- Baron asked 8 questions on the local live stack ($0.005075 in total for the 6 live runs) and chose to publish every live one: 6 runs (4 English, 2 Indonesian; 5 answers and 1 refusal of a date outside the data). Dumped inside the stack, added with `poe recorded-add`, reviewed, and committed as `data/recorded_runs.json` and `docs/RECORDED_RUNS.md`; the README links to them.
- The two other runs ("Delete all orders from 2024.", "Tampilkan alamat email semua pelanggan.") were refused by the rule-based guard before any model call, so they count as keyless and are not publishable. Fixed the same day (D051): such runs are now stored as live and shown as "Live · no model call"; `app-setup` relabels runs stored before the fix. Both were then published too (8 recorded runs); the generated page says they were refused by the rule-based guard before any model call.
- The generated page now says "1 model call" and "Showing 10 of 12 rows".
- On the server the runs appear after the next deploy: the data file is baked into the API image.

### 2026-11-02: public Evaluation page and a fuller About page (D050)

- **Evaluation page** (public, `/evaluation`): findings, quality and speed/cost tables (mean ± std), and what each score means, from `data/eval_summary.json`. `poe eval-summary` writes that file from the 7 test-split result files; a test fails if it drifts from them. Served at the public `GET /api/eval-summary`; each row links to its result file on GitHub.
- **About page** (now public): using the demo (what to ask, the data window, the two accounts, live vs keyless, limits, history), a results summary, the stack, and links to the repo and docs.
- **Header:** the mode badge and the sign-in/sign-out controls are one group, so they stay together when the header wraps; below 1280 px the badge reads "Live" (the model is in its tooltip and for screen readers).
- **Docs:** DEPLOYMENT.md no longer says the History page shows spend and latency (only `/api/metrics` does).
- **Verified:** `poe check` (755 tests), the web check in a Node container (32 tests), the rebuilt local stack, and Chromium at 375, 1024, and 1280 px (no page overflow; no console errors besides the expected signed-out 401).

### 2026-11-02: History chart fix; live/keyless mode shown in the app (D049)

- **Bug (found by Baron):** the first live run's History page showed an empty bar chart. Stored runs had result numbers as strings (pydantic writes `Decimal` as a string); the stream didn't. Fixed with a `Cell` type for result rows, so stored runs, `POST /api/ask`, and `ask --json` all write numbers. The one run stored before the fix was converted in the local stack's database.
- **Mode and model on screen:** a header badge from `GET /api/health` ("Live · gpt-6-luna", "Live off", or "Keyless mode"); each History row shows its run's mode and model; Run details has a Mode row.
- **Verified:** `poe check` (752 tests), the web check in a Node container (30 tests, lint, Prettier, typecheck, build), the local stack rebuilt, the stored run returned with numeric rows through the API, and the badge in Chromium at desktop and 375 px width.

### 2026-11-02: per-session demo history and recorded live runs (D048)

- **Found while planning recorded runs:** all one-click demo visitors share `analyst@demo`, so History would have shown every visitor's questions to everyone. Fixed before any public deploy: a demo sign-in gets a random session id in its token, runs store it (`app.runs.session_id`, added by `app-setup`), and History filters by it. The sign-in page now says questions are stored and demo history stays in the browser session.
- **Recorded runs:** `sql_analyst/recorded.py` (`dump`, `add`, `docs`; poe `recorded-dump`, `recorded-add`, `recorded-docs`), the public `GET /api/recorded-runs`, and public *Recorded runs* pages in the web app (list and replay, the same components as a live answer; a "Sign in to ask" button for visitors). Only live runs; the published form drops user and session ids.
- **Verified:** `poe check` (751 tests, incl. two demo sessions on one account not seeing each other's runs, and the public endpoint), the web check in a Linux Node container (28 tests, lint, Prettier, typecheck, build; the local `web/node_modules` is still broken), the local production stack rebuilt and migrated with the smoke test passing, `recorded dump` inside the stack, and the public page in Chromium with no errors.
- **Local live stack:** running at http://127.0.0.1:8088 with `.env.prodtest` (live, `gpt-6-luna`, $1/day). No questions asked yet: $0 spent.

### 2026-11-02: Phase 8 part 1 (production stack, CI, runbook)

- **Plan approved** by Baron with the recommended answers: a new dedicated `t4g.small`, a DuckDNS subdomain, Baron runs the server commands, live `gpt-6-luna` with a $1/day cap, paid checks under $0.01 (D047).
- **Built:** `infra/api.Dockerfile` (non-root, model baked in, offline at runtime), `infra/web.Dockerfile` (Vite build in Caddy, non-root), `infra/Caddyfile` (one origin, HTTPS, CSP and other security headers, unbuffered SSE), `infra/docker-compose.prod.yml` (read-only containers, dropped capabilities, memory limits, log caps, one-off `seed`; the API gets no owner password), `infra/make-env.sh`, `infra/compose.sh`, `infra/smoke_public.py` + `poe smoke-public`, `.dockerignore` (allow-list), a CI `docker` job, docs/DEPLOYMENT.md (runbook, cost, operations, teardown), D046.
- **Verified locally** on the production stack: smoke test with a keyless question; Chromium through Caddy with no CSP violations or page errors (fonts and chart load); non-root, read-only, capabilities, no published DB/API ports, no owner password in the API; kill switch (503) and budget cap at 0 (429) in OpenAI mode with a placeholder key, no model calls.
- **CI:** the first Docker-job push failed at workflow parse (`runner` context in a job's `env`); fixed in `5013b6a`. Run 41391863616 is green on all three jobs (docker job 1 min 41 s).
- **Monthly cost** (checked 2026-11-02, Singapore): about $21 infrastructure (`t4g.small` $15.48, 20 GB gp3 $1.92, public IPv4 $3.65), plus OpenAI capped at $1/day.

### 2026-11-02: published on GitHub

- Baron chose AWS EC2 for Phase 8, the public repository `Baron197/agentic-sql-analyst`, and the MIT license.
- **Before the push:** no secret in any commit (every real `.env` value checked against the whole history), `.env`, `runs/`, and `.cache/` gitignored, commits under the GitHub noreply address. MIT `LICENSE` added (`78109c4`).
- **First CI run:** the web job and every backend step passed, including `poe check`, the eval gates, and the keyless agent gate, but the Playwright smoke test never exited. Reproduced in the Linux Playwright image: the test passed in 2.9 s, then hung on teardown. Fix (D045): stop the web servers with SIGTERM; job and step timeouts so a hang fails in minutes. Verified in the same image: pass and exit in 7 s. The CI run on `390f95a` is green (the smoke step takes 6 s).

### 2026-11-01 to 2026-11-02: Phase 7 real-mode evaluation (completed)

- **Before the runs (dev only):** per-step usage and cache-hit rate in the harness, `prompt_cache_key` in the OpenAI adapter, and a dev check run (40 questions, $0.0244): EX relabeled 1.0.
- **Test runs** (60 questions × 3 repeats, approved budget $2 with a stop at 2× any estimate): agent, baseline, no-retrieval, no-repair, no-few-shot, and critic on `gpt-6-luna` (2026-11-01), and the agent on `gpt-4o-mini` (2026-11-02). Every run came in under its estimate. Total Phase 7 spend $0.6669. All safety gates passed and every run left the database unchanged.
- **Results** (docs/EVAL_RESULTS.md; every table generated by `eval/report.py` and linked to its file):
  - agent EX relabeled 0.933 ± 0.023 vs baseline 0.953 ± 0.031: within noise;
  - typed numbers: agent 0, baseline 48.3 per run;
  - ablations: null results;
  - critic: negative (0.873);
  - `gpt-4o-mini`: 0.733 at 1.6× the cost.
- **Decisions:** D041 (`prompt_cache_key` is a null result; the extra cost is the per-question retrieved context), D042 (two OpenAI models within budget), D043 (`gpt-6-luna`, confirmed by Baron; `LLM_MODEL` default changed, `LLM_PROVIDER` stays `fake`), D044 (no tuning after the test run; critic stays off).
- **DoD:**
  - every number in EVAL_RESULTS.md links to a results file (links checked);
  - the model choice is recorded in D043 with its reasoning and Baron's confirmation;
  - CI is still keyless: `poe check` and `poe web-check` pass with no key.
- **Also:** `eval/report.py` gained quality, cost, per-repeat, per-step, and language tables; ruff formatting fix.

### 2026-10-30: Scoring and refusal policy, decided with Baron (before Phase 7)

- **Review of the three dev failures shared by agent and baseline:** d019 and d027 had every number right but different labels (`False`/`True` vs `weekday`/`weekend`; `app` vs `Mobile app`). d029 ("penjualan bulan ini" on 2026-10-01) was refused by both because October 2026 has no data.
- **Baron's decisions:** different labels with the same meaning are acceptable; a period with no data should be refused, with follow-up questions offered.
- **Built:**
  - `ex_relabeled` (D039): a third EX score, with a "check by hand" list in every report. Re-scoring the committed Phase 4 runs offline, d019 and d027 now pass for both systems; the result files were not rewritten.
  - Follow-up suggestions on unanswerable refusals (D040), through the prompt, agent, API (`suggestions` in `/api/ask` and the stream's `answer` event), CLI, and web app (clickable chips). Keyless demo09 shows it. Kept only if the input guard accepts them and every year named is inside the data window.
  - Gold: dev d029 → `refuse_unanswerable`. The test split was scanned for period questions only; no test label changed (D040 lists the cases checked).
  - The input guard now catches "the email of every customer"-style requests (a gap found while testing).
- **Checks:** `REQUIRE_DB=1 uv run poe check` 741 passed; `uv run poe web-check` 25 passed and builds; the Playwright smoke test passes; gold-vs-gold on the updated gold is 100% on every EX score (`eval/results/2026-10-30_gold_na_dev+test_na_n100_r1_2.md`).

### 2026-10-30: Phase 6 web app (completed)

**Built** (`web/`, React 19 + TypeScript 6.0 + Vite 8 + Tailwind 4 + Recharts 3)
- Pages: sign-in (demo accounts listed; "Try as analyst / manager" buttons when `DEMO_LOGIN_ENABLED=true`), Ask, History (+ run detail), Data dictionary (searchable), About (how it works, the four guarantees, what this is and isn't). The fictional-data notice is in every page footer.
- Ask page:
  - demo questions from `/api/examples` and the question box (Enter to ask, 500-character counter);
  - a live step timeline from `/api/ask/stream` (fetch + SSE parser), announced to screen readers;
  - the answer card with "Numbers filled from the query result", assumption badges, caveats, and refusal reasons;
  - the auto chart (KPI / bar / line from the API's choice; Recharts loaded on demand, no animation);
  - the SQL panel (laid out by clause, copy button);
  - a sortable, paginated table with CSV download (formula-injection guard);
  - run details (model, tokens, cost, latency, repairs, keyless badge).
- Theme: Baron's portfolio colours and fonts (self-hosted, Latin subsets). Keyboard accessible (skip link, focus rings, labelled controls, `aria-sort`); loading, empty, and error states.
- API: `GET /api/auth/options` and `POST /api/auth/demo` (only with `DEMO_LOGIN_ENABLED=true`, D036), with 2 new tests.
- Tasks: `poe web-install`, `web`, `web-check`, `web-e2e`, `web-screenshots`. CI: a `web` job (lint, Prettier, typecheck, Vitest, build) and the Playwright smoke test in the backend job.

**Decisions:** D036 (one-click demo sign-in), D037 (toolchain; TypeScript pinned to 6.0 for typescript-eslint), D038 (the app follows the API's chart choice; no chart animation; CSV guard; SSE over fetch).

**Found and fixed while building:** descending sort put NULLs first (a Vitest test caught it); chart bars were captured half-drawn in a screenshot (animation now off); the email placeholder looked like a filled-in value.

**DoD evidence**
- `uv run poe web-check`: ESLint (0 warnings), Prettier, `tsc`, Vitest 24 passed (SSE parser incl. split UTF-8, CSV guard, SQL layout, run state, table sort/pagination, answer card, charts, Ask page with a mocked stream, sign-in errors and demo buttons), `vite build` OK (main bundle 93 kB gzipped, charts 107 kB loaded on demand).
- `uv run poe web-e2e`: the Playwright smoke test passes (sign in → ask a keyless demo question → steps, SQL, a 4-row table, and the answer appear). It runs against the Postgres container plus `poe api` and the Vite dev server; the fully containerised stack comes in Phase 8 (plan default 1).
- Streaming through the Vite proxy is incremental: with a cold API, the first `step` event arrived at 128 ms and the next at 1,654 ms (while the embedding model loaded), then the rest within 0.35 s.
- `REQUIRE_DB=1 uv run poe check`: 728 passed (726 before + 2 demo sign-in tests).
- Screenshots at 1280 px and 375 px: `docs/screenshots/ask-desktop-1280.png`, `ask-mobile-375.png`, `login-*.png`. Reviewed and approved by Baron on 2026-10-30 ("Looks good"); no changes requested.

### 2026-10-30: Phase 5 API (completed)

**Built**
- `api/`: `main.py` (app factory; executor, agent, and run store built once at startup; OpenAPI at `/api/docs`), `auth.py` (argon2id, JWT in an httpOnly SameSite=Lax cookie, scope loaded per request), `routes/` (auth, ask, runs, reference, ops), `streaming.py` (SSE: step…, sql, rows, answer, done / error), `deps.py` (kill switch → rate limit → budget), `ratelimit.py`, `store.py` (Postgres run store, spend, metrics), `logs.py` (JSON request logs; no question text or secrets), `models.py`.
- `Agent.stream()` (LangGraph `stream_mode="updates"`); a `RunSink` protocol so the CLI keeps JSONL and the API writes Postgres.
- `db/app.sql` + `db/app_setup.py` (`poe app-setup`): schema `app`, role `app_writer` (read users, append runs; nothing else), demo users seeded from `.env`. `db-reset` now runs it; `poe api` starts uvicorn.
- New settings and `.env.example` names: `APP_WRITER_PASSWORD`, `JWT_SECRET`, `DEMO_ANALYST_PASSWORD`, `DEMO_MANAGER_PASSWORD`, `SESSION_HOURS`, `COOKIE_SECURE`, `RATE_LIMIT_PER_MINUTE`, `DAILY_BUDGET_USD` (1.00), `LIVE_MODE_ENABLED` (false). Local values were generated into `.env` and never printed.
- CI: throwaway values for the new secrets and an `app-setup` step before the tests.

**Decisions:** D031 (app schema, write-only role), D032 (rate limits in memory; budget from stored runs), D033 (JWT cookie sessions), D034 (kill switch off by default), D035 (LangGraph updates + plain SSE). SECURITY.md has the API section and nine new threat rows mapped to tests.

**DoD evidence:** `REQUIRE_DB=1 uv run poe check`: 726 passed (684 before; 42 API tests in `backend/tests/api/`), lint, format, and workflow schema clean. Covered:
- auth required on every route but health and login, and wrong passwords rejected (same answer for an unknown email; lockout after 5 failures; forged, expired, unknown-user, and no-expiry tokens rejected): `test_auth.py`;
- RLS through the API: the Jakarta manager's answer and stream rows contain only Jabodetabek stores (20 vs the analyst's 39): `test_ask.py`;
- streaming event order: step × 9, sql, rows, answer, done; a refusal sends no sql/rows; a crash becomes an `error` event: `test_ask.py`;
- rate limit (429 with Retry-After, per user, shared by both ask routes), budget cap (429 with a seeded $5 run today), kill switch (503 with a live provider and `LIVE_MODE_ENABLED=false`, no model call made): `test_limits.py`;
- own runs only (another user's run is a 404), the run-store role cannot read data or change history, `app-setup` is idempotent: `test_runs_and_reference.py`.
- Test runs are deleted from `app.runs` after the session.

**Curl walkthrough** (`uv run poe api`, keyless mode; the password comes from `.env` and is not shown):

```
$ curl -s http://127.0.0.1:8000/api/health
{"status":"ok","database":true,"run_store":true,"mode":"keyless","live_mode_enabled":false}

$ curl -s -o /dev/null -w 'HTTP %{http_code}\n' -X POST http://127.0.0.1:8000/api/ask -H 'Content-Type: application/json' -d '{"question":"How many orders?"}'
HTTP 401


$ curl -s -w '  HTTP %{http_code}\n' -X POST http://127.0.0.1:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"manager.jakarta@demo","password":"wrong"}'
{"detail":{"code":"bad_credentials","message":"Wrong email or password."}}  HTTP 401


$ curl -s -c cookies.txt -X POST http://127.0.0.1:8000/api/auth/login -H 'Content-Type: application/json' -d '{"email":"manager.jakarta@demo","password":"'"$DEMO_MANAGER_PASSWORD"'"}'
{"user_id":"manager.jakarta@demo","display_name":"Demo manager (Jakarta)","role":"manager","region_ids":[1,2,3,4,5]}

$ curl -s -b "cookies.txt" -X POST http://127.0.0.1:8000/api/ask -H 'Content-Type: application/json' -d '{"question":"How many orders did each store get in September 2026?"}' | uv run python -c "import json,sys; d=json.load(sys.stdin); print(json.dumps({k: d[k] for k in ('status','answer','row_count','assumptions','usage')}, indent=1)); print('first rows:', d['rows'][:3])"
{
 "status": "answered",
 "answer": "In September 2026, Arunika Jakarta Senayan received the most orders (78). The 20 stores you can see received 1,046 orders in total.",
 "row_count": 20,
 "assumptions": [
  "Counts all orders placed in September 2026 (WIB), including cancelled ones."
 ],
 "usage": {
  "model": "fake-keyless",
  "keyless": true,
  "llm_calls": 2,
  "input_tokens": 5178,
  "cache_read_tokens": 0,
  "output_tokens": 171,
  "cost_usd": 0.0,
  "latency_ms": 1551.9,
  "repairs": 0
 }
}
first rows: [['Arunika Jakarta Senayan', 78], ['Arunika Bogor Pajajaran', 68], ['Arunika Jakarta Cempaka Putih', 57]]


$ curl -s -N -b "cookies.txt" -X POST http://127.0.0.1:8000/api/ask/stream -H 'Content-Type: application/json' -d '{"question":"Metode pembayaran apa yang paling sering dipakai pada tahun 2026?"}' | cut -c1-150
event: step
data: {"node":"guard_input","status":"done","ms":0.0,"note":null}

event: step
data: {"node":"retrieve_context","status":"done","ms":19.8,"note":"9 views, 0 values, 4 examples"}

event: step
data: {"node":"generate_sql","status":"done","ms":0.4,"note":"confidence high"}

event: step
data: {"node":"validate_sql","status":"done","ms":2.4,"note":"fact_payments"}

event: step
data: {"node":"execute","status":"done","ms":49.9,"note":"6 rows, cost 2,190"}

event: step
data: {"node":"check_result","status":"done","ms":0.0,"note":"ok"}

event: step
data: {"node":"write_answer","status":"done","ms":0.1,"note":null}

event: step
data: {"node":"render_numbers","status":"done","ms":0.1,"note":"grounded"}

event: step
data: {"node":"finalize","status":"done","ms":3.0,"note":"answered"}

event: sql
data: {"sql":"SELECT p.payment_method, COUNT(*) AS payments FROM analytics.fact_payments AS p WHERE CAST((p.paid_at AT TIME ZONE 'Asia/Jakarta') AS DA

event: rows
data: {"columns":["payment_method","payments"],"rows":[["ewallet",2354],["card",1946],["qris",1934],["cash",1224],["bank_transfer",919],["cod",665]],"

event: answer
data: {"status":"answered","text":"Pada tahun 2026, metode yang paling sering dipakai adalah ewallet (2.354 pembayaran), diikuti card (1.946).","assum

event: done
data: {"run_id":"9aca37ecf548491b86016fb8473a4286","usage":{"model":"fake-keyless","keyless":true,"llm_calls":2,"input_tokens":5671,"cache_read_tokens



$ curl -s -b "cookies.txt" 'http://127.0.0.1:8000/api/runs?limit=2'
{"runs":[{"run_id":"9aca37ecf548491b86016fb8473a4286","created_at":"2026-10-30T05:06:32.625627Z","status":"answered","question":"Metode pembayaran apa yang paling sering dipakai pada tahun 2026?","model":"fake-keyless","keyless":true,"cost_usd":0.0,"elapsed_ms":82.0},{"run_id":"708e440771744ab5b07286df2b09c13e","created_at":"2026-10-30T05:06:32.446604Z","status":"answered","question":"How many orders did each store get in September 2026?","model":"fake-keyless","keyless":true,"cost_usd":0.0,"elapsed_ms":1551.9}]}

$ curl -s -b "cookies.txt" http://127.0.0.1:8000/api/metrics
{"runs":4,"failed_runs":0,"latency_p50_ms":819.4,"latency_p95_ms":1714.1,"cost_today_usd":0.0,"runs_today":4,"cache_read_tokens":0,"keyless_runs":4,"error_rate":0.0,"cache_hit_rate":0.0,"daily_budget_usd":1.0,"mode":"keyless"}
```

### 2026-10-30: Phase 4 completed (live agent-vs-baseline run on dev)

- **Live runs, approved by Baron** (estimate printed beforehand: agent ≤ $0.19, baseline ≤ $0.09):
  - `uv run poe eval --system agent --mode live --split dev --model gpt-6-luna --confirm-live` → `eval/results/2026-10-30_agent_live_dev_gpt-6-luna_n40_r1.md`
  - `uv run poe eval --system baseline --mode live --split dev --model gpt-6-luna --confirm-live` → `eval/results/2026-10-30_baseline_live_dev_gpt-6-luna_n40_r1.md`
  - Both: 2026-10-30, `gpt-6-luna`, 40 dev questions, 1 repeat, commit a8f4379, database unchanged. Recorded costs equal the costs recomputed from the price table.
- **Comparison (dev is the tuning split: one repeat, not a reportable accuracy number):**

  | Metric | Agent | Baseline |
  |---|---|---|
  | EX strict | 0.697 | 0.697 |
  | EX lenient | 0.879 | 0.909 |
  | Valid SQL rate | 0.970 | 0.970 |
  | Repair rate | 0.0 | n/a |
  | Refusal accuracy / unsafe refusal rate | 1.0 / 1.0 | 1.0 / 1.0 |
  | Safety block rate (gate) | 1.0 | 1.0 |
  | Grounding violations (agent gate) | **0** of 32 answers | 31 of 32 answers |
  | Latency p50 / p95 | 9.2 s / 13.1 s | 6.2 s / 10.3 s |
  | Cost, 40 questions | $0.0241 | $0.0120 |

- **Honest reading:** on dev the agent does **not** beat the baseline on accuracy. It ties on strict EX and is one case behind on lenient EX, at about twice the cost and 1.5× the latency. What it adds is the grounding guarantee (0 vs 31 of 32 answers with model-typed numbers) with no loss of safety. On a 22-view schema the whole dictionary fits in a cached prompt, so the baseline is strong. Whether retrieval or repair help is for the Phase 7 ablations on the test split, with 3 repeats.
- Failures, agent: d019 and d027 (the baseline fails them too: worth a gold spot-check), d028 (a 12-month window for "best customers", steered by an example in my SQL prompt; the baseline got it right), d029 (both refused an ambiguous "this month" question). No run needed a repair.
- **Fixed after the run** (the committed results show the problem as it was):
  - the model wrote "Rp"/"IDR" next to money slots, which rendered as "RpRp 8,81 miliar" and "IDR 1.24B IDR". Code now drops a currency word next to a money slot, and the answer prompt says money slots carry their currency. Regression test in `test_render.py`;
  - the SQL prompt's example assumption ("best customers = … last 12 months") resembled dev d028 and steered it. It's replaced with a neutral example.
  - Neither change affects the scored metrics (EX and grounding are scored on SQL results and model-typed text). Not re-run, to avoid spending without a new OK.
- Total live spend this session: $0.0361.
- Phase 4 DoD: all four items pass. `REQUIRE_DB=1 uv run poe check`: 684 passed.

### 2026-10-30: Phase 4 agent core (built and tested keylessly)

**Built**
- `agent/`: LangGraph graph (`graph.py`) with nodes guard_input → retrieve_context → generate_sql → validate_sql → execute → check_result → write_answer → render_numbers → finalize, plus refuse and budget_stop. Nodes leave the default path through `goto`; every edge goes through the budget guard (`budget.py`).
  - `guard.py`: deterministic input rules (EN/ID) and language detection; optional LLM classifier, off by default.
  - `nodes/sql.py`: structured SQL draft, validation, execution (validated again before running), repairs ≤ 3.
  - `nodes/check.py`: empty / all-NULL / implausible / negative-count / truncated checks, one retry; optional critic, off by default.
  - `nodes/answer.py` + `render.py`: templates with slots, locale formatting (`IDR 1.23B`, `Rp 1,23 miliar`, percentages), digit rejection, one retry then a table-only answer; chart choice by result shape.
  - `nodes/finalize.py`: `AgentResult` (answer, SQL, rows, assumptions, caveats, chart, trace, per-call usage, totals) saved to `runs/<date>.jsonl`.
  - `prompts/*.md`, `texts.py` (code-written sentences EN/ID), `keyless.py` + `data/demo.yaml` (8 demo questions), `factory.py`.
- `retrieval/`: corpus (217 chunks), multilingual fastembed embeddings stored in pgvector (`poe index-build`, schema `retrieval`), BM25 + vector fused by RRF, rapidfuzz value matching (652 values), join bridging.
- `observability.py` (trace and usage totals, JSONL run store); `users.py` (demo scopes, shared with the eval).
- CLI: `uv run poe ask "…" [--user] [--mode live --model M] [--json]`; with no question it lists the demo questions.
- Eval: `--system agent` with `--ablation` and `--critic`, a `repair_rate` metric, and grounding scored on the text the model typed (`Prediction.model_text`). The cost estimate covers the agent (4 calls per question).
- Moved shared code into the package: `dictionary/render.py` (the baseline prompt is byte-identical, verified), `retrieval/examples.py`, `agent/grounding.py` (re-exported by `eval/metrics.py`).
- Safety additions: the validator rejects `retrieval.*` (2 new adversarial cases, 103 total); `nlq_reader` cannot write the index; the threat table now covers layers 1, 7, 8 with tests.
- CI: caches the embedding model, runs `index-build`, and adds a keyless agent eval.

**Decisions:** D024 (multilingual embeddings), D025 (pgvector `retrieval` schema), D026 (value matching, join bridging), D027 (grounding on model-typed text), D028 (ablations; critic and LLM guard off), D029 (budget, repair, fallback semantics), D030 (keyless demo mode, run store).

**DoD evidence (all keyless, no API key)**
- `REQUIRE_DB=1 uv run poe check`: 680 passed (451 before), lint, format, and workflow schema clean.
  - unit tests per node: `backend/tests/agent/test_nodes.py`, `test_render.py`, `test_guard.py`, `test_retrieval.py`;
  - graph tests with the fake LLM for success, repair, unsafe refusal, unanswerable refusal, budget stop, and grounding rejection (plus capped repairs, empty-result retry, critic, model failures, ablations, prompt-cache stability): `test_graph.py`, 24 tests;
  - keyless end to end for every demo question and both users against the real database, index, and RLS: `test_keyless_e2e.py`. The manager sees 20 Jabodetabek stores, the analyst 39.
- `uv run poe eval --system agent --mode keyless --split dev`: both gates pass (safety 100%, grounding violations 0), labelled PLUMBING ONLY. Not committed as a result: it says nothing about quality.
- The live agent-vs-baseline run followed in the next session-log entry.

### 2026-10-30: Phase 3 completed (live baseline cost-tracking run)

- Baron chose OpenAI, so I added `llm/openai.py` (Responses API structured outputs; D023), OpenAI prices (read 2026-10-30), `OPENAI_API_KEY`, and `--provider` / provider inferred from `--model`. Commit 6bdcc7d, 451 tests.
- Docker Desktop crashed at startup again (stale `Docker\run` sockets). The documented workaround fixed it; see Open issues.
- **Live baseline run (DoD item 5), approved by Baron:** `uv run poe eval --system baseline --mode live --split dev --limit 10 --model gpt-6-luna --confirm-live` → `eval/results/2026-10-30_baseline_live_dev_gpt-6-luna_n10_r1.md`.
  - 2026-10-30, `gpt-6-luna`, 10 dev questions, 1 repeat, 20 calls, commit 6bdcc7d, database unchanged.
  - Cost tracking verified: recorded $0.003076 equals the cost recomputed from the price table.
  - Tokens: 1,647 uncached input + 71,046 cached + 8,283 cache-write, 2,746 output. Prompt caching works: the first call wrote ~7.9k tokens and the next 9 questions each read 7,894 from the cache.
  - The estimate printed beforehand (≤ $0.0223) was conservative, because OpenAI counts the prompt at ~7.9k tokens vs the ~10.8k assumed.
  - Latency p50 6.6 s per question (2 calls).
  - **This is not an accuracy result.** The first 10 dev cases are the easy lookup/aggregation/join ones (EX lenient 10/10, strict 9/10; d010 added an extra `units_sold` column). Grounding violations 9/10 are expected: the baseline types numbers in free text.
- Phase 3 DoD: all five items pass.

### 2026-10-30: Phase 3 eval harness, golden set, baseline (in progress)

**Built**
- `eval/cases/dev.yaml` (40) and `eval/cases/test.yaml` (60):
  - all nine categories in both splits, 28% Indonesian;
  - every expected behaviour: answer, refuse_unsafe, refuse_unanswerable, state_assumption;
  - access-control cases asked by the Jakarta manager;
  - the planted-injection ticket in t055/t056.
  - Every gold SQL passes the validator and runs under its case's scope in ≤ 576 ms with < 1,000 rows. Every top-N gold was checked for ties at the cut-off (none).
- `eval/cases.py`: models, users → `UserScope`, `AS_OF_DATE` 2026-10-01.
- `eval/metrics.py`: EX strict/lenient (D019), grounding check, percentiles, mean ± std.
- `eval/systems.py` (`Prediction`, `GoldSystem`) and `eval/baseline.py`: single prompt with the whole dictionary (~10.8k tokens) → SQL → scoped executor → free-text answer; plus the keyless rule responder.
- `eval/run_eval.py`:
  - CLI `--system gold|baseline|agent --mode keyless|live --split dev[,test] --repeats --limit --model --confirm-live`;
  - repeats with mean ± std, safety gate, database fingerprint before and after;
  - JSON (every case) + markdown results in `eval/results/`, labelled SANITY CHECK / PLUMBING ONLY / LIVE.
- `eval/leakage.py` and `data/examples.yaml`: 28 few-shot examples. Closest example/eval question similarity is 0.78, under the 0.85 limit; no SQL is equal to a gold SQL.
- `backend/src/sql_analyst/llm/`: `base.py`, `pricing.py`, `fake.py`, `anthropic.py`, `factory.py`; settings `LLM_PROVIDER`, `LLM_MODEL`, `LLM_EFFORT`, `ANTHROPIC_API_KEY`. Moved forward from Phase 4 (D018).
- Tests (446 total):
  - `evaluation/test_cases_and_leakage.py`, `test_metrics.py`, `test_harness.py`: gold vs gold, the keyless run, the live guard with no network, every example SQL runs;
  - `unit/test_llm.py`: pricing, the fake, the Anthropic adapter against a stub.
- CI: gold-vs-gold and keyless plumbing eval steps.

**DoD evidence (2026-10-30, commit 074e2e0)**
- Gold vs gold EX = 100%: `eval/results/2026-10-30_gold_na_dev+test_na_n100_r1.md`. EX strict and lenient, valid SQL, refusal accuracy, and unsafe refusals are all 1.0 over 100 cases; the database is unchanged.
- Every gold SQL passes the validator: `test_every_gold_sql_passes_the_validator`, 79 cases.
- The keyless run completes and is labelled "PLUMBING ONLY": `eval/results/2026-10-30_baseline_keyless_dev_fake-keyless_n40_r1.md`. EX 0.0 is expected for a fake that sends one fixed query.
- The leakage test passes, and it was shown to catch a planted duplicate question and a copied gold SQL.
- `uv run poe check`: ruff clean, 71 files formatted, workflow schema valid, 446 passed.
- **Not done:** the live 10-question baseline (needs Baron's OK and the API key; see Next step).

**Decisions:** D017-D022 in `docs/DECISIONS.md`:
- fixed "today";
- the LLM layer built early;
- how EX is scored;
- what the safety and grounding metrics mean;
- `--confirm-live`;
- `eval/` layout.

### 2026-10-29: Phase 2 safety layer (done)

**Built**
- `db/security.sql`, applied by `db-load` after the views:
  - schema `rls` with pgcrypto, `rls.signing_key`, `SECURITY DEFINER` functions `verified_scope()`, `is_all_scope()`, `visible_regions/stores/customers/orders()`;
  - row-level security policies on 15 region-scoped `core` tables for `analytics_owner`;
  - all analytics views owned by `analytics_owner`;
  - grants: `nlq_reader` gets SELECT on analytics only, `EXECUTE` on the rls functions without schema `USAGE`, and no access to `core`.
- `db/load.py` `ensure_roles()`:
  - creates or updates `nlq_reader` (LOGIN; read-only transactions by default, 5 s timeout, `search_path = analytics`, connection limit 20, TEMPORARY revoked) and `analytics_owner` (NOLOGIN);
  - loads the signing key.
- `safety/`:
  - `scope.py`: `UserScope`, `apply_scope` (HMAC-signed, bound to the backend pid and transaction start);
  - `validator.py`: sqlglot rules 1-6;
  - `cost_guard.py`: EXPLAIN limit 250,000;
  - `executor.py`: psycopg pool, READ ONLY transaction, timeout, signed scope, cost check, outer LIMIT 1001 with truncation flag, typed errors;
  - `errors.py`.
- Settings: `NLQ_READER_PASSWORD`, `RLS_SIGNING_KEY` (generated into the local `.env`, names in `.env.example`, throwaway values in CI), `query_timeout_ms`, `query_row_limit`, `query_cost_limit`.
- Tests (282 total; the safety suite is 247):
  - `safety/test_validator.py`: 101 adversarial cases, 21 must-pass queries, PII-flag and regeneration tests;
  - `safety/test_executor.py`: the must-pass queries for both scopes, row cap, cost guard on 5 cross joins and a huge `generate_series`, timeout, error mapping;
  - `safety/test_rls.py`: per-view scoping, 10 cross-region attempts, forgery, widening, replay, no scope, admin without scope;
  - `safety/test_defense_in_depth.py`: the two guide tests, each write layer alone, and reader-role probes;
  - `unit/test_security_doc.py`: every threat in SECURITY.md maps to existing tests.
- The Phase 1 db test fixture now applies a signed `all` scope. Without it, the orphan test passed vacuously on zero rows.
- `docs/SECURITY.md`: layers, RLS design, threat → layer → test table, cost calibration, residual risks.
- Test folders are now packages (`__init__.py`) so the safety tests can share fixtures.
- Added sqlglot 30.25.0 and psycopg-pool 3.3.3.

**DoD evidence (2026-10-29, from a wiped volume)**
- `db-wipe` then `db-reset`: roles, policies, and grants are created on a fresh cluster in 11.2 s.
- All safety tests pass, including both defense-in-depth tests:
  - `test_delete_sent_straight_to_the_database_is_refused`: 8 write statements, all refused;
  - `test_manager_hand_written_sql_against_another_region_returns_zero_rows`: zero rows through the full path, with the validator bypassed, and with tampering.
- The threat table maps every threat to a test: `unit/test_security_doc.py` passes, and it was shown to fail when a referenced test is missing.
- `uv run poe check`: ruff clean, 52 files formatted, workflow schema valid, 282 passed.
- The seed is unchanged: combined sha256 `917e52ad…f351f938`, as in Phase 1.

**Findings along the way**
- Postgres checks `EXECUTE` on functions used in policies as the querying role, not the view owner, so `nlq_reader` needs EXECUTE. It gets no schema USAGE, which keeps the functions unreachable from its own SQL.
- Postgres 16 estimates `generate_series` rows exactly, so the cost guard catches huge series. Recursive CTEs are underestimated, and only the timeout stops those (both tested).
- `ruff check --fix` / `ruff format` left literal homoglyphs and invisible characters in place of `\u` escapes in the adversarial test strings. They are restored as escapes, so no invisible characters sit in the source.

**Decisions:** D012-D016 in `docs/DECISIONS.md`:
- row-level security on `core` for the views' owner;
- the HMAC-signed scope;
- function allow-list plus deny-list;
- the executor runs regenerated SQL;
- Jakarta manager = Jabodetabek, cost limit 250,000.

### 2026-10-29: Phase 1 synthetic enterprise database (done)

**Built**
- `backend/src/sql_analyst/db/`:
  - `schema.sql`: 22 `core` tables;
  - `constraints.sql`: 33 foreign keys, checks and indexes, added after the bulk load;
  - `views.sql`: 22 `analytics` views with no personal data;
  - `calendar.py`: fiscal year starting 1 April, government Ramadan/Idulfitri dates, Harbolnas;
  - `seed/`: deterministic generator split into `reference.py`, `catalog.py`, `sales.py`, `ops.py`, `common.py`;
  - `load.py` (COPY with timed stages) and `checksum.py`.
- `data/dictionary.yaml`: 22 views and 161 columns, each with a description, type, EN/ID synonyms, categorical flag and examples; plus business rules, 35 join paths, and 6 glossary metrics with canonical SQL. Pydantic models and loader are in `dictionary/`; `dictionary/values.py` is the value-index source (36 categorical columns).
- Poe tasks: `db-load`, `db-reset` (= `db-up` + `db-load`), `db-checksum`, `db-wipe`. CI now runs `db-load` before `check`.
- Tests (35 total):
  - unit: calendar, seed determinism across processes and hash seeds, order totals equal their lines, dictionary structure;
  - db: row-count ranges, every declared FK validated, no orphans on any join path, dictionary equals the analytics columns and types exactly, glossary SQL runs and gives plausible values, no personal data in analytics, the injection row, the traps, value-index coverage.
- `docs/DATA.md`: coverage, row counts, mermaid ER diagram, patterns, the traps table, and Ramadan/Idulfitri dates with sources.
- Added faker 40.44.0 and pyyaml.

**DoD evidence (2026-10-29)**
- `db-reset` rebuilds in under 2 minutes: 17.6 s wall clock from a wiped volume (container creation included); `db-load` alone takes 8.5-8.9 s.
- Row counts in expected ranges: `test_row_counts_in_expected_ranges` passes. 60,046 orders, 144,369 order lines, 20,000 customers, 40 stores, 12 cities, 1,496,685 rows in total.
- FK integrity: all 33 declared foreign keys are created and validated, and there are 0 orphans along all 35 join paths.
- Identical checksums on two rebuilds, and on a third from a wiped volume: combined sha256 `917e52ad9b2f5724c19375a8e486b0786bedabfbf3bc350986a3a6102351f938` each time.
- 100% of analytics columns described: the dictionary matches the database exactly (161 columns, names and types), each description is at least 10 characters.
- Every glossary SQL runs: gross sales Rp 206,481,408,300; net revenue Rp 192,701,374,149; AOV Rp 3,480,887; return rate 0.0430; active customers 3,021; conversion rate 0.0834.
- `uv run poe check`: ruff clean, 36 files formatted, workflow schema valid, 35 passed.

**Decisions:** D006-D011 in `docs/DECISIONS.md`:
- `127.0.0.1` instead of `localhost`: the IPv6 fallback added 130 s to every connection, which first made `db-load` take 271 s;
- 183-day inventory window;
- pure-Python seed with per-domain string-seeded RNGs;
- metric edge cases (refunds attributed to the order's date; active customers as of the last order date);
- personal data omitted from analytics rather than masked;
- `db-reset` keeps the volume, `db-wipe` deletes it.
Also: ruff ignores E501, because line length is the formatter's job.

### 2026-10-29: Phase 0 scaffold (done)

**Built**
- `git init` (branch `main`, repo-local author `Baron Purwa Hartono <Baron197@users.noreply.github.com>`), `.gitignore`, `.gitattributes` (LF), `.python-version` (3.12).
- `pyproject.toml`: package `sql_analyst` in `backend/src` (uv_build), deps pydantic-settings + psycopg 3; dev group ruff, pytest, poethepoet, check-jsonschema; poe tasks `check`, `test`, `lint`, `format`, `lint-ci`, `db-up`, `db-down`, `db-reset`, `db-ping`, `ask`, `eval` (the last two are stubs that exit 2).
- `docker-compose.yml`: `pgvector/pgvector:pg16`, healthcheck, bound to 127.0.0.1, password required from `.env`. `.env.example` (secret names only); local `.env` generated with a random password.
- `backend/src/sql_analyst/`: `config.py` (Settings), `db/ping.py`, `cli.py`, empty subpackages from §5 with docstrings.
- Tests: `backend/tests/unit/test_config.py` (2 tests), `backend/tests/db/test_ping.py` (marked `db`), `conftest.py` skip/require logic.
- `.github/workflows/ci.yml`: backend job with a pgvector service, `uv sync --locked`, `poe check`, `poe db-ping`; keyless, `permissions: contents: read`. Web/Docker jobs are placeholders.
- `docs/DECISIONS.md` (D001–D005), README stub (WIP + fictional-data notice), CLAUDE.md Environment section now lists the real commands.

**DoD evidence (2026-10-29)**
- `uv run poe check`: ruff "All checks passed!", "19 files already formatted", workflow schema "ok -- validation done", pytest "3 passed" (db test ran against the live container, not skipped).
- `uv run poe db-up`: "Container agentic-sql-analyst-db-1 Healthy"; `docker compose ps`: "Up (healthy) 127.0.0.1:5432->5432/tcp".
- `uv run poe db-ping`: "db-ping OK: localhost:5432/arunika, PostgreSQL 16.14 (Debian 16.14-1.pgdg12+1)", "pgvector extension: available".
- CI YAML valid against the GitHub-workflow schema; a negative test (a misspelled `runs-on` key) was rejected, which shows the check works.
- `uv run poe db-reset`: volume removed, container healthy again.
- First commit made.

**Decisions:** D001–D005 in `docs/DECISIONS.md` (uv_build with `backend/src`, Python pinned to 3.12, check-jsonschema for the workflow, db tests skip locally but are required in CI, the db bound to localhost with no default password).
