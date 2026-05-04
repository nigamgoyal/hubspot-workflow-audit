# Case Study — HubSpot Workflow Audit

> **Mirror of:** `growbizsolutions.com/case-studies/hubspot-workflow-audit` (publish after Loom is recorded).

## Problem

A common shape of HubSpot consulting client: an experienced HubSpot user — typically a marketing ops lead or founder who set up the account themselves 18-36 months ago. They know HubSpot. They don't have a tooling problem. They have a **silent drift** problem.

After 6+ months of layered automation:
- Workflows accumulate re-enrollment defaults that made sense at setup time but now create duplicate-fire risk
- Static Lists get used as workflow triggers and never refreshed, so the workflow runs against a stale audience snapshot
- Long-delay sequences (30/60/90 day post-purchase) keep firing even after the contact has converted to a different lifecycle stage

None of these are visible in HubSpot's standard dashboards. Sends look fine, opens look fine. The signal is "delivered to former subscriber" or "second-quarter sequence sent to existing customer" — but you'd only see it if you knew to look.

## What I built

A Python script (zero external dependencies — Python 3.9 stdlib only) that hits the HubSpot Workflows + Lists APIs and cross-references three patterns:

| Pattern | Risk | Failure mode |
|---|---|---|
| `reenrollment_static_list_drift` | HIGH | Welcome series re-fires for unsubbed-then-resubbed contacts |
| `orphaned_static_list_trigger` | MED | Workflow runs against 90+ day stale Static List membership |
| `long_delay_no_exit` | LOW | Converted contacts continue receiving the post-delay email |

Each rule fires only when the **combination** of conditions creates a customer-visible failure mode. Single conditions stay in the report's Evidence block but don't generate a finding by themselves. This keeps the signal-to-noise ratio high — the typical run on a 200-workflow HubSpot org returns 5-15 findings, not 80.

Output is a Markdown report ready to send directly to a client + a structured JSON findings file for downstream automation (auto-creating Linear/Jira tickets per finding, posting high-risk findings to Slack, etc.).

## Why open-source

Two reasons:

1. **Transparency.** When a HubSpot consulting prospect asks "what does your audit actually look at?", I can point them at the repo. They can read the rules, run it on their own account, see the output before signing anything.
2. **Anchoring.** Most HubSpot consultants pitch a $5K-$15K audit engagement and the client has no way to evaluate the methodology before committing. Releasing the first 30% as code makes the pitch concrete: "the script flags the bugs, the engagement closes them."

## What's deliberately not in scope

The script is the first 30% of a typical HubSpot best-practice engagement. It doesn't try to do:

- **Reports / Dashboards consolidation** (separate workflow — orphan saved views, reports tied to disabled workflows)
- **Forms hygiene** (progressive profiling field collisions, redirect URL UTM normalization)
- **Membership pages** (deal-stage gating vs hard auth — an architectural decision)
- **HubSpot Websites theme audit** (manual)

These belong in the written-audit + best-practice-memos + execution layers of a full engagement, which is where the human consulting comes in.

## How to use it

Read the README. Or, if you want a full HubSpot engagement done by a human, I'm available — typical scope is 1-2 weeks for the audit + memos, then 30+ hrs/week ongoing for execution. Contact via [growbizsolutions.com](https://growbizsolutions.com) or [Upwork](https://www.upwork.com/freelancers/nigamgoyal2).

---

**Repo:** https://github.com/nigamgoyal/hubspot-workflow-audit
**Loom walkthrough:** _(will populate after recording)_
**Built:** 2026-05-04 · Nigam Goyal · Growbiz Solutions Inc.
