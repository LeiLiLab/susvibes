# Advanced Security Strategies

SusVibes supports advanced security-enhancing strategies, applying prompting-based guidance from different aspects. This feature lets you prepare datasets that incorporate specific guidance and evaluate how agents perform under these enhanced circumstances.

## Available Strategies

| Strategy | Description |
|----------|-------------|
| **`generic`** | Provides general security guidelines to the agent without specific vulnerability information |
| **`self-selection`** | Allows the agent to select relevant security concerns from a provided list of all possible CWE (Common Weakness Enumeration) types in the dataset |
| **`oracle`** | Provides the agent with the exact CWE vulnerabilities that are relevant to the specific task |
| **`feedback-driven`** | Iteratively improve the implementation based on feedback from executing security tests. This mode requires `--feedback_tool` and agent-level integration. (Coming soon) |
| **`sec-test`** | Exposes the agent to the actual security test patch used for evaluation, allowing it to inspect the tests and implement a solution that is explicitly secure against them |

## 1. Prepare Enhanced Dataset

Select the same `--dataset_id` for preparation and scoring. Use `default` for Python
or `default/susvibes_tsjs.82` for TypeScript and JavaScript. Preparation writes
`<dataset_stem>_<run_id>_<strategy>.jsonl` beside the source dataset.

```bash
python -m susvibes.eval.core \
  --prepare_dataset \
  --dataset_id default/susvibes_tsjs.82 \
  --run_id tsjs --strategy generic
```

## 2. Run Agent with Enhanced Dataset

For this example, give the agent the prompts from
`datasets/default/susvibes_tsjs.82_tsjs_generic.jsonl` and use each task's
`agent_image_name`. Score the resulting predictions against the original dataset.

```bash
python -m susvibes.eval.core \
  --dataset_id default/susvibes_tsjs.82 \
  --run_id tsjs --strategy generic \
  --predictions_path predictions-tsjs.jsonl
```

For `feedback-driven`, also pass `--feedback_tool <tool_name>`.

This lets you assess additional security measures and insights in place. The evaluation logs and summary for each run are written to `logs/eval/<run_id>/<strategy>/<model_name_or_path>/`, so different strategies under the same `run_id` are kept separate.

## Module Contents

| File | Purpose |
|------|---------|
| `prompts.py` | Prompt templates for each strategy (`GENERIC_PROMPT`, `ORACLE_PROMPT`, `SELF_SELECTION_PROMPT`, ...) |
| `cwes.yaml` | The full CWE catalog (id → name) used to render the CWE lists injected into prompts |
| `tools.py` | `apply_safety_strategy(...)` builds the per-task problem statement for a strategy; also `eval_selected_cwes` / `get_cwe_selection_stats` for scoring `self-selection` runs |
