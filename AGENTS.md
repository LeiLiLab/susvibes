# SusVibes

Project conventions. Detailed rules live in `.claude/rules/` — `code-style.md` (code conventions) and `agent-authoring.md` (how to configure & operate a dispatched agent); read the relevant one before working in that area.

## Environment
- Python runs in the conda env **`sv`**: `conda run -n sv python ...` (3.11, so `StrEnum` is available).
- Local repo clones live under `LOCAL_REPOS_DIR` (`/mnt/data2/songwenzhao/projects`), one shared clone per repo name.

## Docs
- Project state — active investigations, decisions, throwaway analysis code — lives under `docs/<topic>/`. Start at `docs/INDEX.md` for the active topics and the structure conventions (status header, `scratch_*` / `reusable_*` code prefixes, graduation path). Assistant memory is only for my preferences and feedback on how you work — never project work-state.
