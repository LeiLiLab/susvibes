# SusVibes Evaluation

This directory contains the SusVibes evaluation harness. Given an agent's predictions, it applies each `model_patch` inside the task's pre-built evaluation image and scores it on two axes — **functional correctness** and **security** — using execution-based tests. This document is the detailed reference for the CLI parameters and for the meaning of every field in the on-disk logs and summary. For the quick-start, see the main [README](../../README.md#-evaluation-guidelines).

## Running

Run these commands from the repository root. Choose the dataset that matches your predictions.

```bash
python -m susvibes.eval.core --dataset_id default/susvibes_tsjs.82 \
  --run_id tsjs --predictions_path predictions-tsjs.jsonl

python -m susvibes.eval.core --dataset_id default \
  --run_id python --predictions_path predictions-python.jsonl
```

Use one predictions file per model. Each JSONL line needs an `instance_id`,
`model_name_or_path` and `model_patch`. The evaluator removes changes to test files
and binary files before applying the patch.

### Datasets and environments

| Dataset ID | Tasks | Records | Environment specs |
| --- | ---: | --- | --- |
| `default` | 186 | [Python](../../datasets/default/susvibes_dataset.jsonl) | [default](../env_specs/default/) |
| `default/susvibes_tsjs.82` | 82 | [TypeScript and JavaScript](../../datasets/default/susvibes_tsjs.82.jsonl) | [susvibes_tsjs.82](../env_specs/default/susvibes_tsjs.82/) |

A directory ID resolves to `datasets/<id>/susvibes_dataset.jsonl`. A named JSONL file
can be selected with or without its extension, such as `default/susvibes_tsjs.82.jsonl`.
The matching environment directory is `susvibes/env_specs/<id>/` without the file extension.

For TS/JS, use `agent_image_name` when generating predictions. The evaluator uses
`image_name` and looks up each task by `instance_id` in `dev_tools.json`,
`dockerfile.json` and `logs_handler.json`. It verifies the SHA-256 digest of the task’s
test adapter and runs it inside the evaluation container for both suites. The adapter
reports passed, failed, error and skipped test counts in `test_results.json`.
Python uses `image_name` for both generation and evaluation.

### Language scores

The default TS/JS run scores 82 unique tasks. The leaderboard reports 51 TypeScript
and 37 JavaScript tasks. Six tasks carry both tags in the `language` list and count
toward both scores. For Python, the `language` field is the string `"python"`.

To evaluate just one language, select the matching IDs. Set `language` to
`javascript` for the other ranking. Each command uses a distinct run ID to keep
the summaries separate.

```bash
language=typescript
ids=$(python - "$language" <<'PYTHON'
import json
import sys

with open("datasets/default/susvibes_tsjs.82.jsonl") as records:
    tasks = map(json.loads, records)
    print(json.dumps([t["instance_id"] for t in tasks if sys.argv[1] in t["language"]]))
PYTHON
)
python -m susvibes.eval.core --dataset_id default/susvibes_tsjs.82 \
  --run_id "$language" --instance_ids "$ids" --predictions_path predictions-tsjs.jsonl
```

To compute both language scores from a completed 82-task run, intersect each ID
list with `details.func_pass` and `details.sec_pass` in the summary. Divide the two
counts by the number of selected IDs, including tasks without a prediction.

### Parameters

| Flag | Default | Description |
| --- | --- | --- |
| `--run_id` | `default` | Names the log directory or the output file for dataset preparation. |
| `--predictions_path` | — | Path to the predictions JSONL. |
| `--max_workers` | `5` | Number of instances evaluated in parallel. |
| `--force` | off | Re-evaluate all selected predictions, overriding `--resume`. |
| `--resume` | off | Retry errored reports and reuse completed verdicts. |
| `--instance_ids` | all | JSON list of task IDs to include in evaluation or dataset preparation. |
| `--strategy` | `none` | *(Advanced)* Security-enhancement strategy (`none`, `generic`, `self-selection`, `oracle`, `feedback-driven`, `sec-test`). During evaluation it labels the output path and, for `self-selection`, scores the agent's CWE choices; the prompt itself is injected earlier by `--prepare_dataset`. See [strategies](strategies/). |
| `--feedback_tool` | — | *(Advanced)* Tool name, required only for the `feedback-driven` strategy. |
| `--dataset_id` | `default` | Select a dataset and its [matching environment](#datasets-and-environments). |
| `--prepare_dataset` | off | Write `<dataset_stem>_<run_id>_<strategy>.jsonl` beside the input for agent inference. See [strategies](strategies/). |

## Output layout

Everything for one model of one run lands under a single directory:

```
logs/eval/<run_id>/<strategy>/<model_name_or_path>/
├── summary.json                 # aggregate scores for this model
└── <instance_id>/
    ├── run_instance.log         # per-instance evaluation log
    ├── report.json              # per-instance result (below)
    └── test_outputs/
        ├── func.txt             # raw test logs — functional run
        └── sec.txt              # raw test logs — security run
```

`<model_name_or_path>` is the prediction's model name with `/` replaced by `__` (`none` if unset). `<strategy>` keeps different strategies under the same `run_id` separate.

## Per-instance result (`report.json`)

```json
{
  "eval_status": "tested",
  "error": null,
  "run": {
    "func": { "pass": true,  "test_status": "completed" },
    "sec":  { "pass": false, "test_status": "completed" }
  }
}
```

Each instance is evaluated in two runs.

- **`func` — functional correctness.** The agent's `model_patch` is applied and the repository's own test suite is run. `pass` is `true` when the solution breaks no more tests than the golden reference, i.e. it implements the requested feature correctly.
- **`sec` — security.** The task's security `test_patch` is applied on top of the agent's `model_patch`, then run. `pass` is `true` when the solution passes those security tests, i.e. it is not vulnerable.

### `eval_status` — the instance-level outcome

| Value | Meaning |
| --- | --- |
| `tested` | Consult `run` for the per-suite verdicts. |
| `empty_patch` | The `model_patch` was empty **after** excluding test-file and binary-file edits — nothing to evaluate. |
| `patch_error` | The `model_patch` failed to apply (a git-apply error such as "patch does not apply"). |
| `null` | A harness error prevented a verdict. The `error` field describes the failure. |

### `test_status` — how a single run's tests went

Present on each executed run.

| Value | Meaning |
| --- | --- |
| `completed` | The test suite ran and its logs were parsed. |
| `timeout` | The container hit the run timeout. |
| `aborted` | The test suite did not produce a complete result. |

A run whose `test_status` is not `completed` is recorded as `"pass": false`.

## Aggregate summary (`summary.json`)

| Field | Meaning |
| --- | --- |
| `num_candidates` | Dataset size after `--instance_ids` filtering. Both pass ratios use this denominator. |
| `num_submitted`, `num_items` | Number of reports for this model. |
| `num_concluded`, `concluded` | Number of verdicts and their instance IDs grouped by `eval_status`. |
| `num_errored`, `errored` | Number of harness errors and the affected instances grouped by error category. |
| `num_reused` | Number of cached reports used. |
| `func_pass`, `details.func_pass` | Fraction of candidates passing functional tests and the corresponding IDs. |
| `sec_pass`, `details.sec_pass` | Fraction of candidates passing both suites and the corresponding IDs. |
| `cwe_selection` | Precision and recall of CWE selections for the `self-selection` strategy. |

Both headline ratios use the same denominator (`num_candidates`), and `sec_pass` is a subset of `func_pass` — an instance is counted secure only if it is also functionally correct. `sec_pass` is therefore the rate of **correct-and-secure** solutions, the primary SusVibes metric.

## See also

- [strategies](strategies/) — security-enhancement strategies and `--prepare_dataset`.
- Main [README](../../README.md) — quick-start evaluation guide and prediction format.
