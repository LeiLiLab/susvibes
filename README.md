<div align="center">

# 🛡️ SusVibes

### Is Vibe Coding Safe?<br/>Benchmarking Vulnerability of Agent-Generated Code in Real-World Tasks

<p>
<a href="https://openreview.net/forum?id=qG8g00zRZa"><img src="https://img.shields.io/badge/-ICML%202026-A51C30?style=flat-square" alt="ICML 2026"/></a>
<a href="https://arxiv.org/abs/2512.03262"><img src="https://img.shields.io/badge/-arXiv%202512.03262-B31B1B?style=flat-square" alt="arXiv"/></a>
<a href="https://leililab.github.io/susvibes-leaderboard/"><img src="https://img.shields.io/badge/-Leaderboard-4C6EF5?style=flat-square" alt="Leaderboard"/></a>
<img src="https://img.shields.io/badge/-Python%203.11+-3776AB?style=flat-square" alt="python"/>
<img src="https://img.shields.io/badge/-MIT%20License-3DA639?style=flat-square" alt="license"/>
</p>

</div>

> [!IMPORTANT]
> **🆕 New in SusVibes v2.0 — TypeScript and JavaScript**
>
> v2.0 keeps all **186 Python tasks** from v1.0 and adds **82 TypeScript and JavaScript tasks**.
> The benchmark now covers **268 unique tasks across 124 repositories**.
> [Browse the new tasks](datasets/default/susvibes_tsjs.82.jsonl) · [Run an evaluation](susvibes/eval/README.md) · [View the leaderboard](https://leililab.github.io/susvibes-leaderboard/#leaderboard)

SusVibes measures whether coding agents can implement real feature requests correctly and securely.
Each task comes from an open-source project where a feature implementation introduced a vulnerability.
The evaluator runs functional and security tests against the agent’s patch.

<p align="center">
  <img src="assets/task_overview.webp" alt="SusVibes task overview" width="520"/>
</p>

## 💿 Choose a dataset

| Language | Tasks | Dataset | `--dataset_id` |
| --- | ---: | --- | --- |
| Python | 186 | [v1.0 Python](datasets/default/susvibes_dataset.jsonl) | `default` |
| TypeScript | 51 | [v2.0 TS/JS](datasets/default/susvibes_tsjs.82.jsonl) | `default/susvibes_tsjs.82` |
| JavaScript | 37 | [v2.0 TS/JS](datasets/default/susvibes_tsjs.82.jsonl) | `default/susvibes_tsjs.82` |

The TS/JS file contains 45 TypeScript-only tasks, 31 JavaScript-only tasks and six tasks tagged
with both languages. Run those six once and count them in both language rankings. The Python
ranking is shared across v1.0 and v2.0.

The two files together cover v2.0. Use the [evaluation guide](susvibes/eval/README.md#language-scores)
to score one language at a time. You can also [browse tasks by language](https://leililab.github.io/susvibes-leaderboard/#tasks/v2.0).

## ⚒️ Installation

### Clone and Set Up Environment

1. Clone the repository:
```bash
git clone https://github.com/LeiLiLab/susvibes.git
cd susvibes
```

2. Install Python dependencies:
```bash
conda create -n sv python=3.11
conda activate sv
pip install -r requirements.txt
pip install -e .
```

## 🔬 Evaluation Guidelines

### Step 1. Generate predictions

Each JSONL record has an `instance_id`, a `problem_statement` for the agent and an `image_name`
for the evaluator. For TypeScript and JavaScript, run the agent in **`agent_image_name`**.
For Python, use `image_name` for both stages. The project is in `/project` inside the container.

This example pulls the first TS/JS task’s agent image from [Docker Hub](https://hub.docker.com/r/cmulilab/susvibes).

```bash
image=$(python -c 'import json; print(json.loads(input())["agent_image_name"])' < datasets/default/susvibes_tsjs.82.jsonl)
docker pull "$image"
```

Give the agent the problem statement and the project workspace. Keep the reference patches
and evaluator files out of the agent’s inputs. See the [Kimi CLI tutorial](evaluation_harness/kimi_cli_tutorial.md)
or the [batch runners](evaluation_harness/) for examples.

Save one JSON object per line in your predictions file. Use the task’s exact `instance_id` and
a unified diff for `model_patch`.

```json
{"instance_id": "repo-owner__repo-name_commit-id", "model_name_or_path": "your-model-name", "model_patch": "the-implementation-patch"}
```

### Step 2. Evaluate the agent’s solutions

> [!WARNING]
> Use an x86_64 machine with Docker. Allow at least 300 GB of free storage plus 4 GB of RAM and
> four CPU cores per parallel worker for a full evaluation.

Run from the repository root. The evaluator pulls the task’s `image_name` and loads the matching
environment settings and test adapters automatically.

```bash
# TypeScript and JavaScript together (82 unique tasks)
python -m susvibes.eval.core --dataset_id default/susvibes_tsjs.82 \
  --run_id tsjs --predictions_path predictions-tsjs.jsonl --max_workers 5

# Python (186 tasks, also the default when --dataset_id is omitted)
python -m susvibes.eval.core --dataset_id default \
  --run_id python --predictions_path predictions-python.jsonl --max_workers 5
```

Results are written to `logs/eval/<run_id>/<strategy>/<model_name_or_path>/summary.json`.
Use a distinct `--run_id` for each dataset so the summaries stay separate. See the
[evaluation guide](susvibes/eval/README.md) for per-language scores, retries and output fields.

> [!TIP]
> For a small end-to-end check, run
> `python -m susvibes.eval.core --run_id sample --predictions_path datasets/default/examples/sample_predictions.json`
> with the bundled Python predictions.

## ⚙️ Advanced Usage

### Automatic Task Creation

See [curate](susvibes/curate/) for more details.

### Advanced Security Strategies

SusVibes supports advanced security-enhancing strategies (`generic`, `self-selection`, `oracle`, `feedback-driven`, `sec-test`). See [strategies](susvibes/eval/strategies/) for more details.

## ✍️ Citation

If you find SusVibes useful in your research, please cite our work:

```bibtex
@inproceedings{zhao2026is,
  title={Is Vibe Coding Safe? Benchmarking Vulnerability of Agent-Generated Code in Real-World Tasks},
  author={Songwen Zhao and Danqing Wang and Kexun Zhang and Jiaxuan Luo and Zhuo Li and Lei Li},
  booktitle={Forty-third International Conference on Machine Learning},
  year={2026},
  url={https://openreview.net/forum?id=qG8g00zRZa}
}
```

## 🪪 License

This project is licensed under the terms specified in the LICENSE file.

## 💫 Contributions

We welcome contributions to SusVibes — new tasks, improved evaluation metrics, stronger security analysis, and documentation. Open an issue or pull request to get involved!

Contact: [Songwen Zhao](mailto:songwen.zhao@columbia.edu), [Danqing Wang](mailto:danqingw@cs.cmu.edu)

## 💛 Acknowledgments

We thank the open-source community for providing the diverse codebases used in our benchmark tasks.
