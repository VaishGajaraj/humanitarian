import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "paired_check.py"


def _module():
    spec = importlib.util.spec_from_file_location("paired_check", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_paired_summary_counts_and_sign_test():
    module = _module()
    first = {"01": 2.0, "02": 2.0, "03": 2.0, "04": 1.0, "05": None, "06": 1.0}
    second = {"01": 1.0, "02": 1.0, "03": 1.0, "04": 1.0, "05": 0.5}
    summary = module.paired_summary(first, second)
    # 04 ties, 05 has no first score, 06 has no partner: three pairs, all higher.
    assert summary == {"pairs": 3, "share_first_higher": 1.0, "sign_test_p": 0.25}


def test_script_reads_local_scores_and_refuses_other_paths(tmp_path, capsys):
    module = _module()
    local = tmp_path / "local"
    local.mkdir()
    scores = local / "scores.json"
    scores.write_text(json.dumps({"scores": {"a-01": 3.0, "a-02": 1.0, "b-01": 1.0, "b-02": 2.0}}), encoding="utf-8")
    assert module.main(["--scores", str(scores), "--first", "a", "--second", "b"]) == 0
    printed = json.loads(capsys.readouterr().out)
    assert printed["pairs"] == 2 and printed["share_first_higher"] == 0.5

    elsewhere = tmp_path / "scores.json"
    elsewhere.write_text(scores.read_text(), encoding="utf-8")
    with pytest.raises(SystemExit):
        module.main(["--scores", str(elsewhere), "--first", "a", "--second", "b"])
