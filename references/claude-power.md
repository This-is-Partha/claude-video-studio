# Claude Power Map (v3.1 — hyper-optimized for current Claude models)

Researched 2026-12-26. Current models: Claude Opus 5.6 / Sonnet 5.6
(released 2026-12-21): 1M-token context, 128K max output, adaptive
thinking always on, effort levels (low/medium/high/xhigh), much stronger
vision + spatial/3D understanding, long-running agentic coding, and a
tendency to check its own work. This package is shaped to spend that
power where it matters and waste none of it.

## Use the power

- **Vision self-check**: Opus 5.6-class vision reads frames well. Always
  render test frames + final contact sheet and LOOK (code/self_review.py).
  One contact sheet beats twelve separate frames (fewer tokens, same eyes).
- **Long agentic runs**: build scene by scene, checkpoint after each
  (code/checkpoint.py). A multihour render is normal; restarting is not.
- **Spatial/3D**: for 3D clay style, describe scene layout numerically
  (positions, camera path) and verify with a test frame before rendering.
- **Adaptive thinking**: give hard steps room — storyboard, character
  design, QA judgment. Do not rush them with terse prompts to yourself.
- **128K output**: write the whole render script in one pass when it fits;
  fewer fragments = fewer inconsistencies.

## Token discipline (power within a limit)

- Progressive disclosure: SKILL.md is the map; open ONLY the reference
  the current step needs. Never read all references "just in case".
- Scripts are RUN, not read: code/*.py costs zero context until executed;
  only their output enters context. Read a script only to debug it.
- Effort routing: low for file checks/renames, medium (default) for
  building, high/xhigh for storyboard + final QA judgment. Sonnet 5.6
  pulls extra tools at default — keep requests scoped to this package.
- Summarize, don't dump: report QA as pass/fail + named flaws, not logs.
- Checkpoint files carry state so a new session reads ~200 tokens of
  state instead of re-reading the whole conversation.
- 1M context is headroom, not a target: lean context = sharper attention
  on the current scene. Chip rule: smaller, denser, faster.
