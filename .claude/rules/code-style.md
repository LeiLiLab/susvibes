# SusVibes code style

Project-specific code conventions. The higher-level approach (think first, simplicity) lives in the global `AGENTS.md`.

When adding a rule here, write only the most general, concise principle it exemplifies — prefer fewer and broader rules over more and specific ones; never encode something so specific it fits one case instead of a class.

## Reuse & consistency
- Before implementing something new, check whether the repo already has a similar implementation. Reuse it, or otherwise mirror the existing pattern.
- When explicitly asked to check code style, go through every name and implementation choice you wrote: ask whether the existing code should have a counterpart, similar logic, or naming it ought to match — if so, find those occurrences one by one and align them.

## Comments & docs
- **Write for your reader.** Before writing any prose — comment, README, log message — picture who reads it and include only what they can follow and need at that level.
- Keep comments minimal — don't narrate edits or leave change-notes/modification markers; a comment or docstring states the current state, never a past one ("now lives", "used to") or a planned one ("lands next"). Write only a comment that earns its place; real explanation belongs in a README, written holistically (framework-level), not scattered inline.
- When you settle on B after A and could've written B right the first time, just say B — don't pile up `not A` negations. Mention A only when it needs attention.
- A README is goal / outcome / usage driven — what the thing is for, what it produces, how to use it — not a walk-through of how it's implemented. Match each layer to its reader: a top-level overview gives *what*, while implementation *how* belongs in the code or a separate reference doc. If one is genuinely needed, make it a separate file.

## Errors
- **Catch the precise exception type** when you can determine it from the library's documented `Raises` / class hierarchy; don't catch a type that can't actually be raised, and reserve bare `except Exception` for genuinely unknown or multi-source failures. (e.g. docker SDK: `containers.create()` raises `APIError`, never `ContainerError`.)
- **`raise` vs `return None`**: a base/low-level helper may `raise`; a higher-level wrapper returns `None` on failure when its caller doesn't use the failure detail, but `raise`s (caller catches and builds the reason once) when the caller needs the message — never construct the same failure message in two places.
- **Per-item worker failure**: a `<x>_single` reports an *expected* per-item failure WITHOUT raising, and one question picks the shape — does the stage cache a per-item report? If it does, `<x>_single` always returns that report and the failure lives in its `error` (check_cov, test_mask, sec_prop, validate, finder, inspect), and the driver summarizes with `get_report_summary`. If it does not, return `(result, None)` / `(None, reason)` and let the driver keep the two states (build_base, build_repo), which `get_two_state_summary` turns into that same summary. A helper *below* `<x>_single` uses `(result, reason)` either way (`run_cov_engine`). The `<x>_threadpool` driver records the failure and keeps going; only a fatal precondition (e.g. a required upstream image absent) `raise`s, and the driver wraps `future.result()` in `except Exception: raise RuntimeError(f"Internal error for {id}: {e}")` to abort the whole run.
- **Don't defend against what can't happen.** If a value is guaranteed upstream, access it directly and let a violation crash — no `.get(...)` / `(None, reason)` fallback for a case that can't occur.
- **"Not found" messages name the role**: `f"<Role> image not found: {name}"` (e.g. `Env`/`Base`/`Dind`/`Eval`), so the log says which image is missing.

## Reports
A stage that runs per item and caches its outcome writes one `report.json` per item; the contract lives in `core/report.py`.

- **`error` is the one invariant** — set exactly when the harness failed to CONCLUDE. Every other field is a conclusion, so a stage's status enum holds only normal outcomes; "it broke" is never a member. `meta` / `reused` are bookkeeping, stripped before a report is projected onto a record; `error` is not, being a conclusion about the run.
- **One reuse ladder, the same two flags everywhere** — a plain run reuses whatever is cached, errored items included; `--resume` re-runs only the errored; `--force` re-runs everything.

## Logging
- All curate logs go through `get_log_dir(run_id, *module)` (`susvibes/curate/constants.py`), grouped **run_id-first**: `logs/curate/<run_id>/<module>/`. Never reintroduce per-stage `*_LOG_DIR` constants.
- Per-instance loggers go through `setup_instance_logger(log_dir / instance_id / "<x>.log", ...)`.
- When writing a log message, read all the existing ones in the repo and match their wording/style, to keep logging consistent.
- When an inner module already logs an event, only add a wrapper on top — don't re-emit what it already logged (e.g. `run_with_timeout` already logs container timeouts).
- **Per-stage loggers**: a stage keeps its `logger` as a module global, created by `init_logger(<stage>_log_dir)` — `init_loggers` when the stage spans modules — called once under `if __name__ == "__main__"`. A stage that reports per item does not need one: its record is the per-item `report.json` plus the run's `summary.json`, and `print_summary` is how a reader sees it. A multi-module stage's `init_loggers` also calls each submodule's own `init_logger(<stage>_log_dir)` — every module owns its `logger` via `setup_logger(<stage>_log_dir, "<module>.log", __name__, ...)`. Pass the log dir explicitly; never keep a shared module-global "current log dir" (it clobbers across stages in one process). Name the run log dir `<stage>_log_dir` (e.g. `process_log_dir`, `check_cov_log_dir`) at the call site and in every param that threads it; reserve plain `log_dir` for a per-instance dir (`<stage>_log_dir / instance_id`).
- **End-of-run pointers**: progress and counts go through `logger`; the final "X saved to `<path>`" pointers are `print`ed, not logged (data outputs first). The closing `print(f"Logs saved to {<stage>_log_dir}.")` sits at the same call site as `init_loggers(...)` — the scope that owns the run log dir (usually `__main__`), not inside a pipeline function.

## Docker
- Build/pull/load images through the `Deployment` factory; name images via `get_image_name(...)`. Don't call the docker client directly.
- For anything docker-related, refer to `susvibes/env.py` and mirror its approach.

## Naming, types & constants
- **Enums & constants** live in the module's `constants.py`; group related constants under a class (an enum, or a plain holder class) when it clarifies them. String-valued enums are **`StrEnum`**, int-valued ones **`IntEnum`** — a member IS its value, so **drop `.value`** except where needed (argparse `choices`, set iteration).
- **Types.** Annotate function signatures (params and return), e.g. `-> Deployment | None`, `-> dict[str, int]`. Use `TypedDict` for structured records (`SusVibesRecord`, `CVERecord`).
- **Agent output schema.** A structured-output `json_schema` declares exactly what the model returns — every field `required`, `additionalProperties: False`; envelope fields the code wraps around the result (`error`, `_meta`) stay out of the schema.
- **CLI.** `argparse`: one `add_argument` per call exploded over its own lines (`(` alone, one kwarg per line, `)` alone), double-quoted strings — mirror `run_evaluation` / `build_repo`. A list-valued arg takes a JSON list via `type=json.loads` (e.g. `--versions '["3.10", "3.11"]'`), not custom comma-splitting.
- **Parallel helpers:** `<x>_single` for the per-item worker, `<x>_threadpool` for the driver (mirror `build_repo` / `validate`).
- **Records vs. raw records** — two shapes, so two names, and never crossed. A curation-dataset record (`CVEFixRecord` / `SusVibesRecord`) is a **`data_record`**, and a collection of them is named for the artifact it is — `fix_dataset` / `task_dataset` / `env_dataset`, or `dataset` where the function is generic over them. A raw CVE record from a `sources/` handler, before `code_test_split` makes a dataset record of it, is a **`record`**, and a collection **`records`**. Loop and comprehension variables over either follow the same names. (A one-letter `r` stays only where the thing is neither — a genexp counting over `reports` / `results`.)
- **Orchestration file:** a module's main file is `core.py`, run via `python -m ...module.core` (no `__main__.py` unless a package needs the `-m package` form, e.g. `mine.check_cov`).
- **Path/name constants by suffix** — full path vs. bare segment, dir vs. file: `*_DIR` = a full (absolute) directory path, `*_PATH` = a full (absolute) file path, `*_DIR_NAME` = a bare directory-name component for joining, `*_FILE_NAME` = a bare file-name component. (`*_NAME` without `FILE`/`DIR` is a plain name, e.g. `DEV_TOOL_NAME = "python"`.)

### Case & leading `_`
PEP 8 baseline, plus one repo convention for functions.

- **Case.** Module-level constant → `UPPER_SNAKE`; variable or runtime object → `lower_snake`. (Exception, left as-is: `__file__` path bases like `root_dir` / `current_dir` are written lower-case by existing convention even though strictly constant.)
- **`_` = mutable hidden state only.** Reserve `_` for module-level mutable state behind an accessor (`_log_dir`, `_llm_cost_total`, `_ts_local`). A constant stays plain `UPPER_SNAKE` and a runtime instance plain `lower` — even when file-private (`HTTP_METHODS`, `ENGINE_DIR`, `docker_client`). (Rare exception: a private string fragment composed into an exported value, e.g. `test/prompts.py`'s `_…`.)
- **Functions — repo convention, differs from PEP 8.** A module-level function never takes `_`, even when module-private (`build_repo_single`, `parse_secresults`). A method takes `_` only when used solely inside its class; a nested local helper may. The `<x>_single` / `<x>_threadpool` family stays public.
