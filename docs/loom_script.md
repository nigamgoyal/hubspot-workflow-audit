# Loom recording script — HubSpot Workflow Audit (3 min target)

**Format:** screen-share + voice. Show terminal + the generated report side-by-side.

**Title for upload:** `HubSpot Workflow Audit — catching the silent customer bugs that accumulate after 6 months`

**Description for upload:**
> 3-min walkthrough of a Python script I built to flag the three patterns that silently break HubSpot customer journeys: re-enrollment + Static List drift, orphaned static-list triggers, and long-delay workflows with no exit criteria. Repo: https://github.com/nigamgoyal/hubspot-workflow-audit · Built by Nigam Goyal / Growbiz Solutions for HubSpot consulting engagements.

---

## Section 1 — Hook (0:00 → 0:25, ~25 sec)

**Visual:** Terminal blank, README open in second pane.

**Voice:**
> Most experienced HubSpot users don't have a tooling problem. They have a silent drift problem. Workflows you set up two years ago are quietly sending the wrong email to the wrong cohort, and the dashboards you trust are showing you green metrics. I built this script — about 200 lines of Python, no external dependencies — to catch the three drift patterns that accumulate quietly inside HubSpot after six months of layered automation. Let me show you what it catches.

---

## Section 2 — The 3 patterns (0:25 → 1:30, ~65 sec)

**Visual:** README scrolled to the patterns table. Highlight each row as you read.

**Voice:**
> Pattern one — high risk. A workflow has re-enrollment set to "all property changes" — usually the safe-looking default — and its trigger is a Static List. A subscriber unsubs from your weekly newsletter, then re-subs three months later. The Static List doesn't know they're already a member, the workflow re-fires, they get the entire welcome sequence again, and they unsub a second time. This time annoyed.
>
> Pattern two — medium risk. A workflow uses a Static List as its trigger, but the list hasn't been refreshed in 90+ days. The script flags it because the workflow is firing against a stale snapshot. People who churned, people who upgraded, all still get treated as "trial signups."
>
> Pattern three — low risk. A workflow has a delay step longer than 30 days but no goal or exit criteria. People who convert mid-sequence still get the post-delay email. Not customer-bug-bad but operationally wasteful.
>
> Each rule fires only when the combination of conditions creates a customer-visible failure mode. Single conditions stay in the Evidence block as warnings — the goal is signal density, not noise.

---

## Section 3 — Live demo (1:30 → 2:30, ~60 sec)

**Visual:** Terminal. Run `python3 hubspot_workflow_audit.py --demo`. Show the 4-finding output. Then `cat report.md | less` and scroll through the markdown.

**Voice:**
> Let me run it. The script ships with a fixture that has each pattern represented. Demo flag means no API call.
>
> [run command]
>
> Four findings — one high, two medium, one low. The report is markdown, ready to send to a client. Each finding has a detail explanation, a suggested fix, and an evidence block with the underlying data. Notice the high-risk one — the welcome series workflow with both the re-enrollment problem AND the orphaned-list problem. That's a single workflow with two compounding bugs.
>
> The findings JSON is structured so you can wire it into your ticketing system — auto-create Linear or Jira tickets per high-risk finding, or post the high-risk ones to Slack.

---

## Section 4 — Real run + the bigger engagement (2:30 → 3:00, ~30 sec)

**Visual:** README scrolled to "What's not in scope" + "Want a full HubSpot audit". Don't show your real HubSpot account.

**Voice:**
> Real-account run is the same command minus `--demo`, plus your Private App token. Takes about three seconds against a HubSpot org with 200 workflows.
>
> The script is the first 30% of a full HubSpot engagement — fully automated, instant. The rest is the written audit, the best-practice memos, and the execution that happens after the script tells you where the bugs are. If you want that engagement done by a human, my contact's at the top of the README. Repo's linked below — fork it, ship it, use it on your own HubSpot accounts. Thanks for watching.

---

## Recording checklist

- [ ] Terminal font ≥ 16pt (legible at 720p)
- [ ] No real HubSpot tokens visible (only `--demo` mode)
- [ ] No real client names in the demo data (already anonymized in fixtures)
- [ ] Camera off (this is screen+voice only)
- [ ] Cut anything that goes beyond 3:30 — buyers skip past 3:00
- [ ] Upload to Loom, set Privacy = Public, copy URL
- [ ] Update Upwork portfolio item description with the Loom URL
- [ ] Update website case study mirror at growbizsolutions.com/case-studies/hubspot-workflow-audit
