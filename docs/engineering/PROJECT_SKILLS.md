# LunarLive project skills

## Discovery and invocation

Open Codex in the LunarLive checkout. Project skills live under
`.agents/skills/<name>/SKILL.md`. Codex searches `.agents/skills` from the working
directory up through the Git root, so these skills are also available from
subdirectories. Each manifest starts with YAML frontmatter containing a
required `name` that matches the folder and a required `description` that
explains the task and when the skill applies. [Codex skill discovery](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills) · [Agent Skills specification](https://agentskills.io/specification)

Select a skill in the Codex skill picker or name it explicitly with
`$skill-name`. For example, enter `Use $cognitive-engineering to investigate
why Nguyệt lost the previous viewer turn. Reproduce offline.` Codex can also
select skills implicitly. Newer Codex CLI versions may initially show names and
locations only, so use an explicit mention for an ambiguous task. If a new
skill does not appear, confirm the working directory and refresh or restart
Codex. [Codex skill activation](https://learn.chatgpt.com/docs/build-skills#how-chatgpt-and-codex-use-skills)

Codex reads applicable repository instructions from [AGENTS.md](../../AGENTS.md).
After choosing a skill, read its body and open only the references needed for
the current mode. This keeps requirements, detailed procedures and evidence in
the project documents that already own them. [AGENTS.md discovery](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [Progressive disclosure](https://agentskills.io/specification#progressive-disclosure)

## Choose by outcome

| Skill | Use when the requested outcome is |
| --- | --- |
| [`lunarlive-project`](../../.agents/skills/lunarlive-project/SKILL.md) | Understand the repository, product direction, current milestone or owner gate. |
| [`cognitive-engineering`](../../.agents/skills/cognitive-engineering/SKILL.md) | Change or diagnose how a turn is queued, contextualized, reasoned, validated, committed or presented. |
| [`character-intelligence`](../../.agents/skills/character-intelligence/SKILL.md) | Diagnose or improve what Nguyệt says, how she says it, or whether her speech fits the viewer and situation. |
| [`memory-engineering`](../../.agents/skills/memory-engineering/SKILL.md) | Determine what persists, who can recall it, where the fact came from, or how correction and deletion propagate. |
| [`retrieval-engineering`](../../.agents/skills/retrieval-engineering/SKILL.md) | Change or benchmark local embedding, ranking, vector persistence or recall through the compiler. |
| [`conversation-evaluation`](../../.agents/skills/conversation-evaluation/SKILL.md) | Design or review a comparison, interpret transcripts, protect the holdout or collect blinded human judgments. |
| [`inference-budget`](../../.agents/skills/inference-budget/SKILL.md) | Prepare an authorized run or examine provider plumbing, usage, settlement, estimates or cost. |
| [`livestream-engineering`](../../.agents/skills/livestream-engineering/SKILL.md) | Prepare voice or broadcast requirements and acceptance checks within the approved scope. |
| [`project-workflow`](../../.agents/skills/project-workflow/SKILL.md) | Deliver a bounded milestone with implementation, evidence, Git delivery and owner review. |

Choose a primary skill, then add a secondary one for a distinct part of the
task. A lost callback starts with cognitive engineering if the expected turn
is absent from compiled context. Add memory engineering if the input is a
stored fact and character intelligence if the evidence arrived and the speech
still mishandled it. The [validation report](SKILL_VALIDATION.md) walks through
eight representative tasks and the applicable checks.

The skills correspond to separate decisions in the repository. Project
orientation resolves what and where to work. The project workflow closes a
milestone. Character intelligence diagnoses speech, cognitive engineering
traces the software path and conversation evaluation defines the evidence that
could establish a behavioral change. Livestream engineering gives future voice
and platform work a distinct route while the roadmap and phase boundary govern
execution. Each skill is instruction-only and links to existing source, policies
and procedures.

## Maintain the skills

1. When changing a launcher, module contract, approval route or roadmap gate,
   check the skills whose activation or workflow depends on it. Keep durable
   invariants in AGENTS.md and current milestones, exact limits, test counts and
   provider findings in their owning documents or code. The roadmap and
   acceptance reports supply dated status.
2. Keep descriptions specific enough to distinguish neighboring tasks. Keep
   the body short and link to authoritative files relative to the skill. Add a
   supporting reference only when it supplies reusable guidance without an
   existing home. Preserve the default invocation policy unless the owner
   requests a change.
3. Validate edited manifests against the Agent Skills specification or the
   bundled skill-creator `quick_validate.py`. Check local link targets and
   anchors. Verify discovery from the repository root and a nested working
   directory. Walk through the affected examples in the validation report,
   including a neighboring task that should choose a different primary skill.
4. Run the repository checks in AGENTS.md. Use offline fixtures to test routing
   and preparation when live work is outside scope. Record validation results
   and residual owner gates with the skills change. Preserve the benchmark
   holdout and keep private approval, usage and transcript artifacts out of Git.

On 2026-12-23, the four skills changed for local retrieval passed the
manifest validator and local reference checks. The Codex App Server listed
all nine repository skills from the project root and from `src/cognitive`.
