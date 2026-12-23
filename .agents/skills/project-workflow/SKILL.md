---
name: project-workflow
description: Deliver or review a LunarLive roadmap milestone, from scope and acceptance through implementation, regression evidence, documentation, Git delivery, and owner review.
---

# Project workflow

Use this skill when the task is to complete or accept a milestone. For a focused
edit, the relevant domain skill and repository instructions usually suffice.

## Workflow

1. Read [AGENTS.md](../../../AGENTS.md), the [current roadmap](../../../docs/roadmap/ROADMAP_V2.md)
   and the latest relevant acceptance report. Inspect Git status, active entry
   points and existing tests. Record the goal, scope and remaining owner gates.
   Preserve unrelated work.
2. Define an observable outcome and evidence for each acceptance gate. Use the
   [architecture acceptance criteria](../../../docs/architecture/ACCEPTANCE_CRITERIA.md)
   for the local runtime and the [Text MVP acceptance](../../../docs/phase-1/MVP_ACCEPTANCE.md)
   and [remaining technical checks](../../../docs/phase-1/REMAINING_TECHNICAL_ACCEPTANCE.md)
   for Phase 1 work. Complete the meaningful in-scope product increment when
   possible. Use a plan as the deliverable when requested or when execution
   depends on owner authorization.
3. Follow the domain workflow. Reproduce a defect through the normal path,
   preserve compatible data and callers, and add targeted coverage when existing
   tests miss the regression. Update only evidence and documentation used to
   operate or accept the change.
4. Run the full suite and workspace validator specified in AGENTS.md, review
   the diff and trace each result to the gate it supports. Protect the holdout
   and private files. Report estimates, blocked gates and unrun acceptance
   checks using the repository evidence labels.
5. Review the staged files for scope and private data. When delivery calls for
   Git, use a focused commit and the authorized remote and branch. Verify the
   resulting state. Give the owner the evidence, remaining decision and any
   scope or stop condition for the next milestone.

## Validate and complete

Check for stale acceptance claims, mock evidence presented as intelligence,
passing tests that bypass the product path, and follow-on milestones started
without review. Close with the tested result and any explicit open owner gate.
