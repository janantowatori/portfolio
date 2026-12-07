# Commercial Operations Platform

## TL;DR

An internal web platform to replace the low-code apps and spreadsheets that five commercial teams of a sister company in the media group use today.
I lead it end to end: I gather requirements from each team, break them into modules, and build it myself with AI coding assistants. The platform foundation is live; business modules are next.

## Context

Sales, marketing, campaign, finance and ad-operations teams ran their daily work on a set of AppSheet apps and shared spreadsheets. Data was spread across many files, access control was coarse, and changes were hard to trace. The goal is one system on a real database, with proper access control and an audit trail.

## My role

Technical project manager and sole builder, working with AI coding assistants.

- **Requirements:** ran an intake with each of the five teams and documented how they work today, including the spreadsheets they share.
- **Breakdown:** split the needs into modules, each with its own written specification (for example, a sales forecast module), so the teams can see what they will get and in what order.
- **Architecture:** wrote down the platform architecture decisions and got them accepted before building.
- **Bridging the transition:** while the new platform is built, I keep the current AppSheet setup useful. I recently delivered a new sponsorship-management module there for the sales team.

## What I built

- **Platform foundation:** a web application on Google Cloud, behind Identity-Aware Proxy, with a managed PostgreSQL database.
- **Access control:** deny-by-default, role-based permissions, user lifecycle management and an administration screen for users and roles.
- **Audit log:** an append-only record of changes, with filtered CSV export.
- **Delivery pipeline:** CI/CD that tests and deploys to staging and production; infrastructure ready for the business modules.
- **Interim module:** a sponsorship-management module in AppSheet, so the sales team gets value before migration.

## Impact

- The production platform is live with user and role management, access control and audit logging.
- Infrastructure and CI/CD are ready, so each business module can ship as soon as it is built.
- The teams have a written, agreed breakdown of what will move from spreadsheets into the platform, and in what order.
- Status: business modules are still in progress; day-to-day work still runs on AppSheet. I do not claim adoption numbers yet.

## Tech stack

Next.js, React, TypeScript, Prisma, PostgreSQL, Google Cloud Run, Identity-Aware Proxy, Jenkins and GitLab CI/CD, Playwright (end-to-end and accessibility tests), AppSheet, Google Sheets, AI coding assistants.

## How it works

```mermaid
flowchart LR
    T[Five commercial teams] -->|intake| R[Requirements per team]
    R --> M[Module breakdown and specs]
    M --> A[Accepted architecture]
    A --> P[Platform foundation: access control, audit log, CI/CD]
    P --> B[Business modules, one at a time]
    L[Current AppSheet apps] -. interim modules .-> T
    B -. replaces .-> L
```

Each team's needs go through an intake, then become a module with its own specification. The platform foundation (access, audit, delivery) is built once and shared. Business modules move over one at a time, while the current AppSheet apps keep running and get interim improvements.

## What I'd do next

- Ship the first business module and move one team off spreadsheets end to end.
- Agree success measures with each team before their module ships, such as time saved per week or fewer manual reconciliations.
- Retire each AppSheet app once its module is in production.
