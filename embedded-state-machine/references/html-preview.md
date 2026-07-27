# State-Machine Overview And HTML Preview

Use this reference only when `docs/state_machines.html` already exists or the user explicitly requests a detailed HTML preview.

## Read And Update Boundary

1. Read `PROJECT.md` and its state-machine index.
2. Read the current HTML overview before implementation files.
3. Read the owner header, then only implementation paths needed to confirm states, APIs, and transitions.
4. Trust executed code when the overview conflicts, then update the overview after authorized behavior changes.

Update the overview only when states, transition guards, completion boundaries, timeout/fault/stop behavior, public APIs, necessary status fields, ownership, or integration points change. Do not update it for threshold tuning, comments, formatting, or local fixes that preserve behavior shape.

## Preview Contract

- Keep the page text-first and concise.
- Include only current states, events/guards, transitions, meaningful actions/timeouts, public APIs, and necessary observation fields.
- Do not generate DOT, Graphviz, Mermaid, SVG topology, canvas diagrams, agent reasoning, tutorials, project-management notes, or validation narration.
- Use `preview` for proposed content, `authorized` only after explicit implementation approval, `implemented` only for source-backed behavior, and `unknown` for unresolved facts.
- HTML preview does not authorize source edits.
- After implementation changes behavior, backfill the source-backed status before finishing.

Keep `PROJECT.md` to a short index such as:

```text
## 状态机总览
detail: docs/state_machines.html
module: app_track - Mission owner; status exposes state/progress/reason.
```
