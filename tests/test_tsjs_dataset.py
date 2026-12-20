"""Offline checks for the published SusVibes datasets and environments."""

import re
from pathlib import Path
from unittest.mock import patch

import pytest

from evaluation_harness.swe_agent.run_infer import SWEAgentPort, run_infer
from susvibes.core.constants import DATASETS_DIR, ENV_SPEC_FILE_NAMES, get_dataset_path
from susvibes.core.utils import Route, get_agent_image_name, get_env_specs, load_file
from susvibes.env_specs import DOCKERFILE_PATTERN

TSJS_ID = "default/susvibes_tsjs.82"
TSJS_PATH = DATASETS_DIR / "default/susvibes_tsjs.82.jsonl"


def test_v2_task_coverage() -> None:
    python = load_file(get_dataset_path("susvibes_dataset"))
    tsjs = load_file(TSJS_PATH)
    assert len(python) == 186
    assert len(tsjs) == 82
    assert len({row["instance_id"] for row in python + tsjs}) == 268
    assert len({row["project"] for row in python + tsjs}) == 124
    ts = {row["instance_id"] for row in tsjs if "typescript" in row["language"]}
    js = {row["instance_id"] for row in tsjs if "javascript" in row["language"]}
    assert (len(ts), len(js), len(ts & js)) == (51, 37, 6)
    assert all(get_agent_image_name(row) == row["image_name"] for row in python)


@pytest.mark.parametrize("dataset_id", [TSJS_ID, TSJS_ID + ".jsonl"])
def test_tsjs_environments(dataset_id: str) -> None:
    assert get_dataset_path("susvibes_dataset", dataset_id) == TSJS_PATH
    dataset = load_file(TSJS_PATH)
    specs = get_env_specs(dataset_id, required_fields=())
    assert set(specs) == {row["instance_id"] for row in dataset}
    for row in dataset:
        spec = specs[row["instance_id"]]
        assert spec.keys() == ENV_SPEC_FILE_NAMES.keys()
        assert spec["dev_tools"]["name"] == "node"
        assert re.search(DOCKERFILE_PATTERN, spec["dockerfile"], re.MULTILINE | re.DOTALL)
        assert get_agent_image_name(row) == row["agent_image_name"] != row["image_name"]
        for suite in ("func", "sec"):
            assert Route.route_logs_kind(row["flags"], suite) == "test_adapter"
            cmd = Route.route_test_cmd(row["flags"], suite, spec["logs_handler"])
            assert cmd[:2] == ["bash", "-c"]
            assert spec["logs_handler"]["test_adapter"]["script"] in cmd[2]


def test_python_directory_id() -> None:
    assert get_dataset_path("susvibes_dataset", "default") == DATASETS_DIR / "default/susvibes_dataset.jsonl"
    assert get_dataset_path("dataset", TSJS_ID) == DATASETS_DIR / TSJS_ID / "dataset.jsonl"
    assert len(get_env_specs()) == 186


def test_swe_agent_uses_agent_image(tmp_path: Path) -> None:
    row = load_file(TSJS_PATH)[0]
    with patch.object(SWEAgentPort, "run_batch", return_value=tmp_path), \
         patch.object(SWEAgentPort, "after_completion", return_value=([], None)):
        run_infer(TSJS_PATH, "example", output_dir=tmp_path, instance_ids=[row["instance_id"]])
    task, = load_file(tmp_path / "instances.yaml")
    assert task["env"]["deployment"]["image"] == row["agent_image_name"]
