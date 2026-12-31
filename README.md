# SignalDesk
**Which company deserves a discovery call for an AI workflow pilot?**

[Open the dashboard](https://sumanth0718.github.io/signaldesk-lh2/) · [Edit the intake sheet](https://docs.google.com/spreadsheets/d/1BYdYqSNj8F59PyfKJkIPPNPqpcRgK5kRrIPTkY88xcU/edit) · [Inspect runs](https://github.com/Sumanth0718/signaldesk-lh2/actions/workflows/run.yml)

## Try it

1. In Sheet1, add a company and its root domain in A and B, for example **Notion** and **notion.so**. Use public information only. Columns C–H belong to the agent.
2. Wait for a scheduled sweep (every 15 minutes, subject to GitHub queue delays) or [open a refresh issue](https://github.com/Sumanth0718/signaldesk-lh2/issues/new?title=Refresh%20SignalDesk&body=Please%20run%20the%20company%20queue.) and submit it with that exact title. Maintainers can also run Research from Actions.
3. Check the same row for the verdict. Search the dashboard by domain, expand a cited source and compare it with the rationale. Remove a signal in the stress test to see the policy ceiling change. This is a deterministic simulation, separate from inference.
4. Query the [JSON feed](https://sumanth0718.github.io/signaldesk-lh2/data.json) or link directly to [Stripe](https://sumanth0718.github.io/signaldesk-lh2/#stripe.com). The browser checks for updates every minute.

## What counts as fit?

The hypothetical customer is a B2B team with a recurring process and a credible way to integrate a narrowly scoped AI pilot. The decision is whether to investigate, not a prediction of willingness to buy. A pricing page can support commercial feasibility but says little about internal workload.

| Call | Standard |
|---|---|
| Pursue | Identifiable workflow, pricing or integration surface, and at least two cited observations. Verify the proposed opportunity in a call. |
| Review | Missing, weak or conflicting signals. A deferred inference is explicitly labelled and has 0% confidence. |
| Pass | Observed offering is outside the target workflow. Lack of access alone never justifies rejection. |

Confidence is a bounded model estimate, not a calibrated probability. Product evidence starts with a 45% ceiling. Verified pricing and integration pages each raise it by 20 points. Without product evidence the agent defers. Product-only pages are capped at 35% for review (20% for very short pages). Explicit placeholder or parked domains are screened out. A postprocessor anchors common workflow topics to literal terms, shortens pilot suggestions and supplies topic-specific questions where needed. The model and policy jointly produce the final record. MX confirms infrastructure only. It cannot qualify a company. Product pages share a publisher and may repeat the same marketing claim.

## Data path

    Google Sheets → Python worker → Chromium + DNS + GitHub
                         ↓
                  Qwen via Ollama → policy checks → SQLite
                                                      ├─ authenticated Sheets batch update
                                                      └─ JSON + searchable GitHub Pages UI

- **Source and sync.** A service account with no project roles has edit permission on one spreadsheet. The worker reads up to 500 rows, then re-reads domains before writing C–H with RAW values. Reordering during research is handled. A small race remains between the final read and write.
- **Evidence.** Playwright launches Chromium and reads visible body text on public HTTPS pages, following selected first-party links. It rejects non-public DNS answers, limits requests to the submitted domain and its subdomains, blocks service workers and skips challenge pages. No signed-in sessions, login handling or CAPTCHA solving. Google DNS supplies independent MX records. A public GitHub organization is accepted only if its profile website matches the domain.
- **Judgment.** Qwen 2.5 3B runs on the runner CPU using Ollama's structured output. The prompt separates observation, proposed pilot and uncertainty. Numeric references are checked against the collected signals. A valid ID does not guarantee semantic support. Review the linked excerpts before contacting anyone.
- **Persistence.** SQLite uses the normalized domain as primary key. The [database branch](https://github.com/Sumanth0718/signaldesk-lh2/tree/database) persists the binary checkpoint between ephemeral containers. One workflow at a time prevents competing writers. This suits a small public demonstration. Git history retains old public research. Never use private leads or sensitive data.
- **Resilience.** A sweep attempts six distinct uncached or expired domains. Decisions are reused for 24 hours, deferred rows retry after ten minutes on a subsequent sweep. A failed refresh can retain the last decision with its original timestamp. Invalid domains are skipped. A platform-wide outage may require another run. The dashboard keeps showing the last successful deployment.
- **Deployment.** The backend runs as a scheduled Docker job. Pages serves the static dashboard and JSON between runs. No always-on server or paid inference key. Checks and Research are independent workflows. The public refresh issue is visible to everyone and requires a GitHub login. The dashboard and feed require no login.

## Reproduce

Use a public GitHub repository with free standard Linux runners and set Pages source to GitHub Actions. Create an empty database branch before the first run, for example from a clean clone:

    git branch database "$(git commit-tree "$(git mktree </dev/null)" -m 'Initialize database')"
    git push origin database

Enable Google Sheets API in a dedicated project. Create a service account, share the Sheet with its email as editor and set Actions secrets SHEET_ID and SHEETS_JSON (full credential JSON). Keep keys outside the checkout. Create Sheet1 with the columns Company, Domain, Fit, Confidence, Reason, Follow-up, Sources and Checked UTC. Replace project links in web/index.html for a fork. Run Research once and verify the deployment step.

Local development uses Python 3.12+, Chromium and a running Ollama server:

    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    playwright install chromium
    python -m unittest -v
    ollama pull qwen2.5:3b
    export OLLAMA_MODEL=qwen2.5:3b
    export SHEET_ID='your-sheet-id'
    export SHEETS_JSON="$(cat /secure/path/service-account.json)"
    mkdir -p state
    python agent.py
    python -m http.server 8000 --directory web --bind 127.0.0.1

Open http://127.0.0.1:8000. The local default when OLLAMA_MODEL is unset is llama3.2. Docker reproduction is in .github/workflows/run.yml.

## Next iteration

Move checkpoints to managed Postgres for private workloads, switch to short-lived workload identity, enforce network restrictions outside Chromium, and use stable row IDs for concurrent edits. Measure agreement against human-labelled examples before changing thresholds. For scale, use a queue and a warm model so a small update does not require a new runner to pull model weights.

Built for the LH2 AI Labs Automation Intern assignment · Sumanth L · AI-assisted implementation.
