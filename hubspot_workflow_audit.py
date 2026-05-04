#!/usr/bin/env python3
"""
HubSpot Workflow Audit — flags re-enrollment / list-drift / orphan-workflow patterns
that quietly break customer journeys after 6+ months of HubSpot accumulation.

Scope (Phase 1 — Workflow + List drift):
  - Workflows with re-enrollment = "all property changes" + Static List enrollment
    → high re-fire risk on subscriber churn-and-return
  - Static Lists used as enrollment triggers AND not updated > 90 days
    → likely orphaned, workflow firing on stale snapshot
  - Workflows with > 30-day delays AND no exit-criteria check
    → subscribers stuck in send window after they've already converted

Run:
  # Demo (no API call)
  python hubspot_workflow_audit.py --demo

  # Real audit
  export HUBSPOT_PRIVATE_APP_TOKEN=pat-...
  python hubspot_workflow_audit.py --report-out report.md

Outputs:
  - report.md (human-readable, ready for client review)
  - findings.json (structured, for downstream automation)

Author: Nigam Goyal (Growbiz Solutions) — built for Upwork portfolio + first-engagement audits
License: MIT
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass, field
from typing import Any


HUBSPOT_API_BASE = "https://api.hubapi.com"
REQUEST_TIMEOUT = 30


# ─── Risk classification ────────────────────────────────────────────────────

RISK_HIGH = "HIGH"
RISK_MED = "MEDIUM"
RISK_LOW = "LOW"


@dataclass
class Finding:
    risk: str
    workflow_id: str
    workflow_name: str
    pattern: str  # short machine-readable identifier
    detail: str   # human-readable explanation
    suggested_fix: str
    evidence: dict[str, Any] = field(default_factory=dict)


# ─── HubSpot API thin wrapper ──────────────────────────────────────────────


class HubSpotClient:
    def __init__(self, token: str):
        if not token:
            raise ValueError("HubSpot Private App token required (HUBSPOT_PRIVATE_APP_TOKEN)")
        self.token = token

    def _get(self, path: str, params: dict[str, str] | None = None) -> dict:
        url = HUBSPOT_API_BASE + path
        if params:
            url += "?" + "&".join(f"{k}={v}" for k, v in params.items())
        req = urllib.request.Request(
            url,
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            return json.loads(resp.read())

    def list_workflows(self) -> list[dict]:
        data = self._get("/automation/v3/workflows")
        return data.get("workflows", [])

    def list_lists(self) -> list[dict]:
        # v1 API still works for list metadata; v3 ILS is the long-term home
        data = self._get("/contacts/v1/lists")
        return data.get("lists", [])


# ─── Audit rules ────────────────────────────────────────────────────────────


def audit_reenrollment_drift(workflows: list[dict], lists_by_id: dict[int, dict]) -> list[Finding]:
    """High-risk pattern: re-enrollment = all property changes + Static List trigger.

    A subscriber who unsubs/re-subs flips the property the workflow listens for,
    re-fires the entire welcome series despite already having received it. Static
    List membership doesn't auto-update so duplicates accumulate silently.
    """
    findings: list[Finding] = []
    for wf in workflows:
        reenrollment = (wf.get("reEnrollmentTriggersAvailable") or {}).get("triggers") or []
        # HubSpot exposes re-enrollment policy under different keys depending on
        # workflow type. We check the most common shape and the v3 alias.
        policy = (
            wf.get("reEnrollmentTriggerSetting")
            or wf.get("recurringSetting")
            or {}
        )
        allow_all_property = bool(
            policy.get("allowReEnrollmentOnAllPropertyUpdates")
            or policy.get("triggerOnAllPropertyChanges")
        )
        # Triggers are stored under "triggers" or "enrollmentCriteria". We look for
        # any trigger that names a list_id and check whether that list is Static.
        triggers = wf.get("triggers") or []
        for trig in triggers:
            list_id = trig.get("listId") or trig.get("listMembershipFilter", {}).get("listId")
            if not list_id:
                continue
            list_meta = lists_by_id.get(int(list_id)) or {}
            list_type = (list_meta.get("dynamic") is False) and "STATIC" or "ACTIVE"
            if allow_all_property and list_type == "STATIC":
                findings.append(Finding(
                    risk=RISK_HIGH,
                    workflow_id=str(wf.get("id")),
                    workflow_name=wf.get("name", "(unnamed)"),
                    pattern="reenrollment_static_list_drift",
                    detail=(
                        f"Workflow re-enrolls on ALL property changes AND triggers "
                        f"off Static List '{list_meta.get('name', list_id)}'. "
                        "Subscribers who unsub-then-resub will re-fire the entire "
                        "sequence even though they're already in the static list."
                    ),
                    suggested_fix=(
                        "Either: (a) tighten re-enrollment to a single property "
                        "(e.g. lifecyclestage), OR (b) convert the Static List to "
                        "an Active List with explicit exit criteria so HubSpot "
                        "removes already-enrolled contacts from the trigger."
                    ),
                    evidence={
                        "list_id": list_id,
                        "list_name": list_meta.get("name"),
                        "list_type": list_type,
                        "reenrollment_policy": "all_property_changes",
                    },
                ))
    return findings


def audit_orphaned_static_list_triggers(workflows: list[dict], lists_by_id: dict[int, dict]) -> list[Finding]:
    """Medium-risk: workflow uses a Static List for enrollment, list hasn't been
    refreshed in > 90 days. Likely orphaned — workflow runs against stale snapshot.
    """
    findings: list[Finding] = []
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=90)
    for wf in workflows:
        for trig in wf.get("triggers") or []:
            list_id = trig.get("listId") or trig.get("listMembershipFilter", {}).get("listId")
            if not list_id:
                continue
            list_meta = lists_by_id.get(int(list_id)) or {}
            if list_meta.get("dynamic") is not False:
                continue  # only static
            updated_ms = list_meta.get("updatedAt") or 0
            if not updated_ms:
                continue
            updated = dt.datetime.fromtimestamp(updated_ms / 1000, tz=dt.timezone.utc)
            if updated < cutoff:
                findings.append(Finding(
                    risk=RISK_MED,
                    workflow_id=str(wf.get("id")),
                    workflow_name=wf.get("name", "(unnamed)"),
                    pattern="orphaned_static_list_trigger",
                    detail=(
                        f"Static List '{list_meta.get('name')}' last updated "
                        f"{updated.date()} ({(dt.datetime.now(dt.timezone.utc) - updated).days} days ago). "
                        "Workflow runs against stale membership snapshot."
                    ),
                    suggested_fix=(
                        "Refresh the list (or convert to Active), then verify "
                        "downstream workflow still has the right cohort. Add a "
                        "property-based exit criterion to prevent re-fires."
                    ),
                    evidence={
                        "list_id": list_id,
                        "list_name": list_meta.get("name"),
                        "list_updated_at": updated.isoformat(),
                        "stale_days": (dt.datetime.now(dt.timezone.utc) - updated).days,
                    },
                ))
    return findings


def audit_long_delays_no_exit(workflows: list[dict]) -> list[Finding]:
    """Low-risk: workflow has a delay step > 30 days AND no exit criteria.

    Subscribers who convert mid-delay will still receive the post-delay email
    even though they're no longer the right audience.
    """
    findings: list[Finding] = []
    for wf in workflows:
        actions = wf.get("actions") or []
        has_long_delay = any(
            (a.get("type") == "DELAY" or a.get("actionType") == "DELAY")
            and (a.get("delayMillis") or 0) > 30 * 24 * 60 * 60 * 1000
            for a in actions
        )
        has_exit = bool(wf.get("goalCriteria") or wf.get("exitCriteria"))
        if has_long_delay and not has_exit:
            findings.append(Finding(
                risk=RISK_LOW,
                workflow_id=str(wf.get("id")),
                workflow_name=wf.get("name", "(unnamed)"),
                pattern="long_delay_no_exit",
                detail="Workflow has a >30 day delay step but no goal / exit criteria — converted contacts continue receiving the sequence.",
                suggested_fix="Add a goal criterion that matches the conversion event so HubSpot pulls converted contacts out of the active branch.",
                evidence={"max_delay_days": ">30"},
            ))
    return findings


# ─── Report rendering ──────────────────────────────────────────────────────


def render_markdown_report(findings: list[Finding], wf_count: int, list_count: int) -> str:
    by_risk = {RISK_HIGH: [], RISK_MED: [], RISK_LOW: []}
    for f in findings:
        by_risk[f.risk].append(f)

    lines = []
    lines.append("# HubSpot Workflow Audit Report")
    lines.append("")
    lines.append(f"_Audit run {dt.datetime.now().isoformat(timespec='minutes')} · "
                 f"{wf_count} workflows scanned · {list_count} lists cross-referenced_")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- **High-risk findings:**   {len(by_risk[RISK_HIGH])}")
    lines.append(f"- **Medium-risk findings:** {len(by_risk[RISK_MED])}")
    lines.append(f"- **Low-risk findings:**    {len(by_risk[RISK_LOW])}")
    lines.append("")
    lines.append("> High-risk = silent customer-facing bug (duplicate sends, wrong audience).")
    lines.append("> Medium = data debt that becomes a bug in the next major change.")
    lines.append("> Low = inefficient but not customer-visible.")
    lines.append("")

    for risk in (RISK_HIGH, RISK_MED, RISK_LOW):
        if not by_risk[risk]:
            continue
        lines.append(f"## {risk}-risk findings")
        lines.append("")
        for f in by_risk[risk]:
            lines.append(f"### `{f.pattern}` — {f.workflow_name} (workflow `{f.workflow_id}`)")
            lines.append("")
            lines.append(f"**Detail:** {f.detail}")
            lines.append("")
            lines.append(f"**Suggested fix:** {f.suggested_fix}")
            lines.append("")
            if f.evidence:
                lines.append("**Evidence:**")
                lines.append("```json")
                lines.append(json.dumps(f.evidence, indent=2, default=str))
                lines.append("```")
                lines.append("")
    if not findings:
        lines.append("## All clear")
        lines.append("")
        lines.append("No workflow / list drift patterns detected. Re-run after each major workflow change or every 90 days as part of HubSpot hygiene cadence.")
    return "\n".join(lines)


# ─── Demo / fixture data ──────────────────────────────────────────────────


def load_demo_data() -> tuple[list[dict], list[dict]]:
    """Realistic synthetic data showing each finding type."""
    demo_path = os.path.join(os.path.dirname(__file__) or ".", "sample_data")
    workflows = json.load(open(os.path.join(demo_path, "demo_workflows.json")))
    lists_ = json.load(open(os.path.join(demo_path, "demo_lists.json")))
    return workflows, lists_


# ─── Main ──────────────────────────────────────────────────────────────────


def main() -> int:
    p = argparse.ArgumentParser(description="HubSpot Workflow Audit")
    p.add_argument("--demo", action="store_true",
                   help="Run on bundled fixture data (no API call)")
    p.add_argument("--token", default=os.environ.get("HUBSPOT_PRIVATE_APP_TOKEN"),
                   help="HubSpot Private App token (or set HUBSPOT_PRIVATE_APP_TOKEN env)")
    p.add_argument("--report-out", default="report.md",
                   help="Path to write Markdown report (default: report.md)")
    p.add_argument("--findings-out", default="findings.json",
                   help="Path to write structured findings (default: findings.json)")
    args = p.parse_args()

    if args.demo:
        workflows, lists_ = load_demo_data()
    else:
        if not args.token:
            print("ERROR: pass --demo or set HUBSPOT_PRIVATE_APP_TOKEN", file=sys.stderr)
            return 2
        client = HubSpotClient(args.token)
        try:
            workflows = client.list_workflows()
            lists_ = client.list_lists()
        except urllib.error.HTTPError as e:
            print(f"ERROR: HubSpot API {e.code} {e.reason}", file=sys.stderr)
            return 1

    lists_by_id = {int(l["listId"]): l for l in lists_ if l.get("listId")}

    findings = []
    findings += audit_reenrollment_drift(workflows, lists_by_id)
    findings += audit_orphaned_static_list_triggers(workflows, lists_by_id)
    findings += audit_long_delays_no_exit(workflows)

    report_md = render_markdown_report(findings, len(workflows), len(lists_))
    with open(args.report_out, "w") as f:
        f.write(report_md)
    with open(args.findings_out, "w") as f:
        json.dump([asdict(x) for x in findings], f, indent=2, default=str)

    risk_counts = {r: sum(1 for f in findings if f.risk == r) for r in (RISK_HIGH, RISK_MED, RISK_LOW)}
    print(f"Audit complete: {len(findings)} findings "
          f"({risk_counts[RISK_HIGH]} high · {risk_counts[RISK_MED]} medium · {risk_counts[RISK_LOW]} low)")
    print(f"  Report:   {args.report_out}")
    print(f"  Findings: {args.findings_out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
