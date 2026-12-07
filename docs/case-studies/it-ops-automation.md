# IT Operations Automation Suite

## TL;DR

Jenkins-driven automation for onboarding, offboarding, helpdesk requests and IT auditing, handling ~30 onboardings per month and up to ~100 interns per period; running in production since 2021.
It cut onboarding from ~10 min → 1–2 min per person and offboarding from ~1 working day → ~2 hours.

## Context

Joiners and leavers meant repeating account, license and asset tasks by hand across many systems. The work was slow and error-prone, with ~30 onboardings per month and intern waves of up to ~100 people per period during government internship programs.

## My role

Designed and built; sole developer. The idea was mine, and I still maintain it.

- **Coordination with HR:** for 5 government internship waves so far (up to ~100 interns each), I work with HR on candidate data and start dates, and the automation runs a few days before each intern's first day.
- **Process agreement with IT and DevOps:** I gathered the offboarding steps for each platform and agreed the process with IT and DevOps before automating it.

## What I built

- **Onboarding automation.** A request row in a Google Sheet triggers a Jenkins job that creates the Google Workspace and Cloud Identity account and license, generates 2-Step Verification backup codes, adds the user to the relevant Basecamp project and Google Chat spaces, opens task cards in Basecamp and syncs the change to asset management. Status is written back to the sheet per system.
- **Offboarding automation.** Processes accounts across 13 platforms, sequentially, including blocking the GitLab account on exit.
- **Asset management on Snipe-IT**, kept in step with the people lifecycle above.
- **Helpdesk automation**, run as Jenkins jobs.
- **Google Workspace auditing:** group posting policies, Drive activity logs and user data.
- **Office network monitoring.**
    - Office network at 15-second resolution, replacing a 5-minute MRTG setup.
    - Self-hosted on-prem VictoriaMetrics and Grafana; routers and switches polled via SNMP, access points and clients via the UniFi Controller API.
    - Covers ~400 wireless client devices.
- **Domain email authentication checker** for SPF, DKIM and DMARC.

## Impact

*Approximate figures, owner-provided.*

| Measure | Before | After |
|---|---|---|
| Onboarding, per person | ~10 min | 1–2 min |
| Offboarding, per person | ~1 working day | ~2 hours |

- Volume handled: ~30 onboardings per month, and up to ~100 interns per period during government internship programs.
- Helpdesk automation in continuous use since 2021; network monitoring since 2019.

## Tech stack

Jenkins, Google Workspace, Cloud Identity, Google Chat, Google Sheets (request intake), GitLab, Basecamp, Snipe-IT, VictoriaMetrics, Grafana, SNMP, SPF/DKIM/DMARC checks.

## How it works

```mermaid
flowchart LR
    A[Request row in a Google Sheet] --> B[Jenkins job]
    B --> C[Google Workspace & Cloud Identity]
    B --> D[GitLab]
    B --> E[Basecamp task card]
    B --> F[Snipe-IT asset record]
    C --> G[Status written back to the sheet]
    D --> G
    E --> G
    F --> G
```

A request row in a Google Sheet starts a Jenkins job that runs the steps against each system and writes the status back to the sheet per system. Network monitoring is a separate system: SNMP and the UniFi Controller API feed VictoriaMetrics, visualised in Grafana.

## What I'd do next

- Add a self-service request form so requesters do not depend on the sheet.
- Add a dashboard for job outcomes and failures.
- Extend the audit jobs to report policy drift on a schedule.
