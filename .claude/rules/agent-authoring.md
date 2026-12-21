# Authoring dispatched agents

How to configure and operate a **dispatched agent** — its prompt, rollout, and (for a headless
Claude Code agent) permissions. **Prompt** and **rollout** are general: any dispatched agent, any
framework or model. The **permission architecture** is specific to a **headless Claude Code** agent
run via the Claude Agent SDK (e.g. `mine`'s `inspect` / `find_commit`), and rests largely on tested
`dontAsk`-mode behavior.

## General principles

Apply to any dispatched agent regardless of framework or model.

### Prompt — goal-oriented, scaled to the model

Define the goal precisely; that part is non-negotiable. For a **strong model**, keep the prompt
lightly goal-oriented — state the goal and constraints, don't over-specify steps, let it find the
path. If **cost** forces a **weaker model**, dial goal-orientation down a notch and add more
explicit guidance to compensate.

### Rollout — small first, read the trajectories

Don't scale blindly. Run a small batch first, **read the agents' trajectories** to confirm they
operate as intended, and calibrate against any known-answer cases before expanding.

## Claude Code (headless): permissions — fail-closed

For a headless Claude Code agent (`claude-agent-sdk`), design the tool config first. Sort the
task's tools into three sets:

- **Full possible set** — every tool the task could use end-to-end.
- **Directly-approved set** — safe to run unconditionally, at any argument, no per-call review.
- **Fine-grained set** — needs a per-call, argument-aware ruling. Often empty; when it is, drop the
  hook and the design degrades cleanly to "whitelist + default-deny".

Wire it as:

- `permission_mode="dontAsk"` — **fail-closed**: a call runs only on a matching allow rule, else
  denied; nothing is available by default. Deny the un-authorized, don't allow-then-blacklist — the
  posture a security-eval agent should have.
- `tools=` **full possible set** — the **availability** gate. Narrow to the task's real minimum;
  capabilities left out (network, MCP) are cut at the root.
- `allowed_tools=` **directly-approved set** — static pre-approval; runs straight through, skips
  the hook.
- **PreToolUse hook** on the **fine-grained set** — available in `tools` but not pre-approved, so
  every call enters the hook for an argument-aware `allow` / `deny`.

`tools` decides whether a tool **exists**; `allowed_tools` + hook decide whether an existing tool
**may run**. The three sets partition `tools`, and directly-approved ∩ fine-grained = ∅ — no tool
is both statically approved and per-call ruled. The hook must cover all three outcomes — approve
the legitimate, deny the dangerous with a reason, and **tip gray-area calls to deny** — since a
silent ruling falls to default-deny and would kill legitimate calls.

**Verified (tested, not inferred):**

- Under `dontAsk`, `can_use_tool` is **not** consulted — unapproved calls are denied outright (dead
  code in this mode).
- Under `dontAsk`, the PreToolUse hook **runs** and its `allow` / `deny` are honored. Negative
  control: same call, hook the only difference, flips deny → allow.
- The hook's `permissionDecisionReason` returns to the model **verbatim** — structured refusal
  feedback plus an over-reach audit trail.

> **`allowed_tools` does not restrict the toolset** — it's a permission allowlist only. Omitting
> `tools` exposes the CLI's *full* default set (currently broad, well beyond read/write/bash).
> Availability is `tools`, full stop. Confirmed against the SDK on Bedrock; treat any "use
> `allowed_tools` to limit tools" guidance as wrong.

*Example* — `mine`'s read-only investigation agents (`inspect` / `find_commit`) run `dontAsk` with
their `tools` set also pre-approved in `allowed_tools` and an **empty fine-grained set (no hook)**:
their Bash use is read-only git / GitHub-API calls with nothing dangerous to gate, and containment
is structural (`clone.agent_clone` hands them the bare blobless clone — no work-tree to write into,
and the one clone no other stage resets under them). See `docs/mine-filters`
for the trajectory evidence and the per-agent tool choices.
