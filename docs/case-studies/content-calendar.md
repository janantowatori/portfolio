# Vidio Calendar

## TL;DR

An internal calendar web app for the Technical Project Management (TPM) team, showing match schedules, events, match VODs and films/series on the streaming platform.
It replaced a shared Google Sheet with an access-controlled app, and I took it from idea to production on my own, starting in May 2026.

## Context

The TPM team kept the content calendar in a shared Google Sheet. The data can include schedules that are not yet public, so a spreadsheet that many people can open and edit was a poor fit for something that needs restricted access and a consistent view.

## My role

Designed and built; sole developer. The idea was mine, and I covered the whole lifecycle:

- **Requirements:** gathered needs from the TPM team, the app's users.
- **Build and delivery:** application, deployment pipeline and load testing.
- **Production readiness:** ran the readiness assessment myself; DevOps did the final review.
- **Release:** rolled out in stages rather than in one cut-over.

## What I built

- **Calendar app.** A FastAPI application with views for match schedules, events, match VODs and films/series.
- **Data layer.** Four Google Sheets sources are fetched in parallel on the server, processed into DataFrames with Pandas and queried through an in-memory DuckDB, with a local Parquet cache.
- **Credentials kept on the server.** The Sheets credentials never reach the browser. Access uses a read-only scope through Workload Identity, so there are no key files.
- **Restricted access.** Runs on GKE behind an HTTPS load balancer with Identity-Aware Proxy.
- **On-demand refresh.** A separate IAP-protected refresh endpoint lets TPM operators reload the data themselves.
- **Delivery pipeline.** CI builds and tests the image, promotes a tested image tag to production, and automatically opens a GitOps merge request that FluxCD applies.
- **Load testing.** A k6 load test found an out-of-memory problem under concurrent load, which I fixed.
- **Production readiness.** The service passed the company's production-readiness review.

## Impact

*Qualitative; no user-count figures are available.*

- The shared spreadsheet workflow was replaced by an access-controlled app, which suits data that may include unpublished schedules.
- One person took it from idea to production, covering application, infrastructure and delivery.
- TPM operators can refresh the data on demand instead of waiting on someone else.

## Tech stack

FastAPI, Google Sheets, Pandas, DuckDB, Parquet, GKE, Identity-Aware Proxy, Workload Identity, FluxCD, GitLab CI, Artifact Registry, k6.

## How it works

```mermaid
flowchart LR
    S[Google Sheets, 4 sources] --> A[FastAPI app with in-memory DuckDB]
    A --> P[(Parquet cache)]
    A --> G[GKE behind IAP]
    G --> U[TPM team]
    R[IAP-protected refresh endpoint] --> A
    subgraph Delivery
        B[CI build] --> T[Test] --> M[Promote tagged image] --> MR[GitOps merge request] --> F[FluxCD deploy]
    end
    F --> G
```

The app fetches the four sheets in parallel on the server and builds DataFrames. It answers queries from in-memory DuckDB and keeps a local Parquet cache. Users reach it only through Identity-Aware Proxy. For delivery, CI builds and tests the image and promotes a tested tag to production. It then opens a GitOps merge request that FluxCD applies to the cluster.

## What I'd do next

- Add per-team saved views or filters so each team sees its own slice of the calendar.
- Add automated refresh on a schedule, alongside the on-demand endpoint.
- Surface data-quality problems in the source sheets, such as missing dates, to the people who maintain them.
