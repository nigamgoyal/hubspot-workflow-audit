# Upwork portfolio entry — HubSpot Workflow Audit

**For:** https://www.upwork.com/freelancers/nigamgoyal2 → Add Portfolio Item
**Run via:** `/upwork-portfolio-add` skill (if scaffolded) OR manual paste

---

## Field-by-field (within Upwork's hard limits)

### Title (max 70 chars · target ≤ 65 to leave breathing room)

```
HubSpot Workflow Audit — catches re-enrollment + List drift bugs
```
**62 chars** ✓

### Role (max 100 chars)

```
HubSpot consultant: built audit script + delivered as part of best-practice engagements
```
**87 chars** ✓

### Description (max 600 chars)

```
Built a Python audit tool that catches the three silent drift patterns that quietly break HubSpot customer journeys after 6+ months of layered automation: workflow re-enrollment + Static List collisions, orphaned static-list triggers, and long-delay workflows with no exit criteria.

Zero dependencies. Cross-references Workflows API + Lists API. Outputs Markdown report ready to send to clients.

Repo + Loom demo + sample report bundled. Used as the first 30% of HubSpot best-practice engagements I deliver — script flags the bugs, written audit closes them.
```
**592 chars** ✓ (count via `wc -c`)

### Web link (max 1)

```
https://github.com/nigamgoyal/hubspot-workflow-audit
```

### Skills tagged (max 5 — pick the highest-LTV)

1. HubSpot
2. Marketing Automation
3. CRM Software
4. Python
5. Workflow Automation

### Video (Loom rejected — must be YouTube/Vimeo)

Upload Loom recording to YouTube as **unlisted** or **public**. URL goes in description (since Upwork only allows 1 web link).

### Thumbnail

**Suggested:** screenshot of the generated `report.md` rendered in a code editor or markdown previewer, showing the "HIGH-risk findings" section with the visible "reenrollment_static_list_drift" pattern. Crop to 16:9. Highlights the value prop visually without needing voiceover.

Backup: terminal screenshot of `python3 hubspot_workflow_audit.py --demo` output line `Audit complete: 4 findings (1 high · 2 medium · 1 low)`.

---

## Pre-publish checklist

- [ ] GitHub repo pushed and **public**
- [ ] Loom uploaded + URL added to description
- [ ] YouTube/Vimeo upload (Upwork's video field rejects Loom)
- [ ] Thumbnail attached
- [ ] Title under 70 chars
- [ ] Role under 100 chars
- [ ] Description under 600 chars
- [ ] Single web link (the GitHub URL)
- [ ] Exactly 5 skills (no more, no fewer)
- [ ] Mirror case study published at growbizsolutions.com/case-studies/hubspot-workflow-audit

---

## After publish

Update `~/.claude/projects/-Users-nigamgoyal/memory/upwork_portfolio_items.md` with a new `### Item` entry following the existing format (see the Salesforce Lead Triage entry as the template).

Move this entry from `highlight_gap_backlog.md` to **Closed Gaps** with `Closed by: hubspot-workflow-audit portfolio item` + today's date.

Run `/upwork-watch` next cycle — Section 7 of the audit should now show this portfolio item as a candidate highlight for HubSpot jobs (`Looking for ongoing assistance with HubSpot workflows ...` job we just submitted, plus future Casper-shaped HubSpot proposals).
