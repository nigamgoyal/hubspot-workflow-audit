# HubSpot Workflow Audit

> Catches the silent customer-facing bugs that accumulate in HubSpot after 6+ months of layered automation — duplicate sends, stale audience snapshots, converted contacts still receiving the cold sequence.

A 200-line Python script (zero external dependencies) that hits the HubSpot API, cross-references workflow re-enrollment policies against List type / freshness, and emits a Markdown report ready to send to a client.

**Built by:** [Nigam Goyal](https://growbizsolutions.com) · Growbiz Solutions · Toronto. Originally built as a first-engagement audit for HubSpot consulting work on Upwork.

---

## Why this exists

Most "experienced HubSpot users" don't have a tooling problem — they have a **silent drift** problem.

A subscriber unsubs from your weekly newsletter, then re-subs three months later. Your "welcome series" workflow has re-enrollment set to "all property changes" because that was the safe default in 2022 when you set it up. The trigger list is Static, so HubSpot doesn't know they're already in it. The subscriber gets the entire 5-email welcome sequence again, three months after they first received it. They unsub a second time, this time annoyed.

You don't see this because the workflow's success metrics look fine — sends went up, opens went up. The only signal is your "delivered to former subscriber" rate creeping up over six months.

This script flags the three patterns that cause that drift before the customer-visible bug fires:

| Pattern | Risk | What it catches |
|---|---|---|
| `reenrollment_static_list_drift` | **HIGH** | Re-enrollment = "all property changes" + Static List trigger → duplicate-fire risk on subscriber churn |
| `orphaned_static_list_trigger` | MEDIUM | Static List used as workflow trigger AND list hasn't been refreshed in >90 days → stale audience snapshot |
| `long_delay_no_exit` | LOW | Workflow has a >30-day delay step AND no goal/exit criteria → converted contacts still receiving the post-delay email |

---

## Quick start

```bash
# Demo (no HubSpot account needed)
python3 hubspot_workflow_audit.py --demo

# Real audit
export HUBSPOT_PRIVATE_APP_TOKEN=pat-na1-...
python3 hubspot_workflow_audit.py --report-out client_audit.md
```

Outputs:
- `report.md` — human-readable, ready to send to the client
- `findings.json` — structured, for downstream automation (e.g. ticket auto-creation in Linear / Jira)

See `sample_data/sample_report.md` for what a real run looks like.

## HubSpot setup (one time)

Create a Private App in your HubSpot account with these scopes:
- `automation` (read workflows)
- `crm.lists.read` or `crm.objects.contacts.read` (read lists)
- `crm.schemas.contacts.read` (resolve list metadata)

Copy the access token. Pass it via `--token` or `HUBSPOT_PRIVATE_APP_TOKEN` env var. The script never persists the token to disk.

## Audit rule rationale

Each rule fires only when the combination of conditions creates a customer-visible failure mode. Single-condition triggers (e.g. "re-enrollment on all property changes") are flagged as soft warnings in the report's Evidence block but don't generate a finding by themselves. The goal is signal density, not noise.

If you want to extend the rule set, add another `audit_*` function in `hubspot_workflow_audit.py` returning `list[Finding]` and wire it into `main()`. The dataclass schema is stable.

## What's not in scope (yet)

- **Reports / Dashboards consolidation** — separate audit (planned). Reports tied to disabled workflows and orphan saved views.
- **Forms hygiene** — progressive profiling field collisions, redirect URL UTM normalization.
- **Membership pages** — deal-stage gating vs hard auth. Architectural review, not script-able.
- **HubSpot Websites theme audit** — manual.

These are part of a larger HubSpot best-practice engagement (typically delivered as a written audit + 3 best-practice docs over 1-2 weeks). The script is the first 30% — fully automated, instant. The rest is consulting.

## License

MIT. Use it on your own HubSpot accounts, fork it, ship it as part of your own services. If you spot a missing pattern that's bitten you, open an issue.

---

**Want a full HubSpot audit done by a human?** [Contact me](https://growbizsolutions.com) — typical engagement is the script run + a written audit doc + 3 best-practice memos + ongoing execution at 30+ hrs/wk. I'm on Upwork as [Nigam Goyal](https://www.upwork.com/freelancers/nigamgoyal2).
