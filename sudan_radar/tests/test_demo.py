import importlib.util
import json
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "fixtures" / "fake_plumbing_check.py"


def test_demo_runs_and_separates_clear_synthetic_damage(capsys):
    spec = importlib.util.spec_from_file_location("demo_synthetic", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    assert module.main() == 0
    output = json.loads(capsys.readouterr().out)
    for signal in ("backscatter", "coherence"):
        assert output[signal]["groups"]["all"]["auc"] > 0.9
