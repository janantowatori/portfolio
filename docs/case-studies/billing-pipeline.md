# Multi-Cloud Billing Pipeline

## TL;DR

A scheduled pipeline that pulls cost and usage data from 8 vendors (Aiven, Akamai, AWS, Azure, Datadog, GCP, OTP and Tencent) into spreadsheets, dashboards and an internal developer portal, so the team can see and question cloud spend. I extended it during 2026 with data-quality checks, daily visibility, usage metrics and alerting.

Built on a pipeline a colleague started; I designed and built the extensions below.

## Context

Cloud and vendor spend arrives in different shapes: APIs, invoices and billing exports, each with its own timing and quirks. GCP and Aiven are the highest-attention spend, so gaps or late corrections in that data matter. The pipeline gathers it into one consistent place. My work started from the question of where the data could be wrong or arrive too late, and what the team would only find out about after the fact.

## My role

A colleague built the base pipeline, including the vendor fetchers and the dashboards. I did not create those. I designed and built the extensions listed below, working from my own ideas, as part of my 2026 work on the pipeline. I am also the liaison to finance and to vendors for invoice and contract reviews; contract renewals are decided by the VP and CTO.

## What I built

- **Datadog daily visibility.** Integrated the Datadog usage-attribution API and added a daily cost fetcher, so Datadog cost is visible daily instead of only monthly. The Datadog job now fails on an API 403 instead of silently passing.
- **Usage metrics.** Added usage amount and unit metrics to the cost exports for AWS, GCP, Akamai and Datadog, so cost can be read next to what was consumed.
- **Tencent finalization gate.** The fetcher verifies that a month's bill is finalized before trusting it, and rechecks finalized months.
- **Akamai commitments and fallbacks.** Posts a chat warning when a commitment term has expired or is about to, limited to once per billing month. Added a Billing API fallback with HTTP request metrics, and invoice-model cost for commitment-billed products.
- **GCP attribution fallbacks.** Organization-attribution fallbacks so costs are not left unattributed.
- **AI-generated cost brief.** Rolled a short AI-generated cost brief out to all billing fetchers.
- **Failure alerts.** Chat notifications when any billing pipeline job fails.

## Impact

*Qualitative; I do not publish cost figures.*

- Bad or unfinalized billing data is caught before it is relied on, rather than noticed later.
- Contract expiry on commitment-billed Akamai products is flagged ahead of time.
- Datadog cost moved from monthly to daily visibility.
- Failed jobs, including Datadog API 403 authorization failures, now surface in chat.

## Tech stack

Python, Jenkins (scheduled jobs), Google Sheets, Google Chat, Backstage, vendor billing and usage APIs, LLM-generated summaries.

## How it works

```mermaid
flowchart LR
    V[Vendor APIs: Aiven, Akamai, AWS, Azure, Datadog, GCP, OTP, Tencent] --> F[Fetchers run as scheduled Jenkins jobs]
    F --> G{Validation gates}
    G -->|Tencent bill finalized?| O
    G -->|Akamai Billing API fallback| O
    G -->|GCP attribution fallback| O
    O[Cost and usage exports] --> S[Spreadsheets and dashboards]
    O --> B[AI cost brief]
    O --> P[Internal developer portal]
    F -.->|job failure| C[Chat alerts]
    G -.->|Akamai term expired or expiring| C
```

Each vendor has a fetcher that runs as a scheduled Jenkins job. Before data is trusted it passes checks and fallbacks, such as the Tencent finalization check and the GCP attribution fallbacks. The result goes to spreadsheets, dashboards and the internal developer portal, with an AI-generated brief per fetcher. Chat messages report job failures and Akamai commitment terms that have expired or are about to.

## What I'd do next

- Reconcile exported totals against vendor invoices automatically, so differences are flagged without manual comparison.
- Extend the daily view beyond Datadog to the other vendors that expose daily data.
- Add anomaly alerts on sudden jumps in spend, not only on job failures.
