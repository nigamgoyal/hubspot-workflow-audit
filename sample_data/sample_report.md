# HubSpot Workflow Audit Report

_Audit run 2026-05-04T17:32 · 4 workflows scanned · 4 lists cross-referenced_

## Summary

- **High-risk findings:**   1
- **Medium-risk findings:** 2
- **Low-risk findings:**    1

> High-risk = silent customer-facing bug (duplicate sends, wrong audience).
> Medium = data debt that becomes a bug in the next major change.
> Low = inefficient but not customer-visible.

## HIGH-risk findings

### `reenrollment_static_list_drift` — Welcome series — new trial signups (workflow `18374521`)

**Detail:** Workflow re-enrolls on ALL property changes AND triggers off Static List 'Trial signups (last 30d) — STATIC SNAPSHOT'. Subscribers who unsub-then-resub will re-fire the entire sequence even though they're already in the static list.

**Suggested fix:** Either: (a) tighten re-enrollment to a single property (e.g. lifecyclestage), OR (b) convert the Static List to an Active List with explicit exit criteria so HubSpot removes already-enrolled contacts from the trigger.

**Evidence:**
```json
{
  "list_id": 5001,
  "list_name": "Trial signups (last 30d) \u2014 STATIC SNAPSHOT",
  "list_type": "STATIC",
  "reenrollment_policy": "all_property_changes"
}
```

## MEDIUM-risk findings

### `orphaned_static_list_trigger` — Welcome series — new trial signups (workflow `18374521`)

**Detail:** Static List 'Trial signups (last 30d) — STATIC SNAPSHOT' last updated 2024-12-15 (505 days ago). Workflow runs against stale membership snapshot.

**Suggested fix:** Refresh the list (or convert to Active), then verify downstream workflow still has the right cohort. Add a property-based exit criterion to prevent re-fires.

**Evidence:**
```json
{
  "list_id": 5001,
  "list_name": "Trial signups (last 30d) \u2014 STATIC SNAPSHOT",
  "list_updated_at": "2024-12-15T00:00:00+00:00",
  "stale_days": 505
}
```

### `orphaned_static_list_trigger` — Q4 2024 product launch — push to existing customers (workflow `18374522`)

**Detail:** Static List 'Active customers — Pro tier (Q4 2024 segment)' last updated 2024-09-30 (581 days ago). Workflow runs against stale membership snapshot.

**Suggested fix:** Refresh the list (or convert to Active), then verify downstream workflow still has the right cohort. Add a property-based exit criterion to prevent re-fires.

**Evidence:**
```json
{
  "list_id": 5002,
  "list_name": "Active customers \u2014 Pro tier (Q4 2024 segment)",
  "list_updated_at": "2024-09-30T00:00:00+00:00",
  "stale_days": 581
}
```

## LOW-risk findings

### `long_delay_no_exit` — Demo follow-up — 7 / 14 / 30 day cadence (workflow `18374530`)

**Detail:** Workflow has a >30 day delay step but no goal / exit criteria — converted contacts continue receiving the sequence.

**Suggested fix:** Add a goal criterion that matches the conversion event so HubSpot pulls converted contacts out of the active branch.

**Evidence:**
```json
{
  "max_delay_days": ">30"
}
```
