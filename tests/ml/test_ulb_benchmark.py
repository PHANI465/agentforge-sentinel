"""ULB benchmark rules on a tiny synthetic file. The private dataset is never needed."""
import hashlib
import json

import numpy as np
import pytest

from experiments.ulb_creditcard import benchmark


def write_arff(path, rows):
    header = ["@relation tiny", *(f"@attribute {name} numeric" for name in benchmark.COLUMNS[:-1]),
              "@attribute Class {'0','1'}", "@data"]
    body = [",".join([*(repr(float(v)) for v in row[:-1]), f"'{int(row[-1])}'"]) for row in rows]
    path.write_text("\n".join([*header, *body]) + "\n", encoding="ascii", newline="\n")
    return {"rows": len(rows), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def tiny_rows(count=1500):
    rng = np.random.default_rng(3)
    rows = np.empty((count, len(benchmark.COLUMNS)))
    rows[:, 0] = np.sort(rng.integers(0, 36_000, count))
    rows[:, 1:29] = rng.normal(size=(count, 28))
    rows[:, 29] = rng.gamma(2, 40, count).round(2)
    rows[:, 30] = rng.random(count) < 0.06
    rows[rows[:, 30] == 1, 1:4] += 2.0
    return rows


@pytest.fixture
def tiny(tmp_path, monkeypatch):
    """The committed protocol, pointed at a synthetic file and a temporary results folder."""
    data = tmp_path / "tiny.arff"
    rows = tiny_rows()
    protocol = json.loads(benchmark.PROTOCOL.read_text(encoding="utf-8"))
    protocol["dataset"].update(write_arff(data, rows))
    protocol["uncertainty"]["replicates"] = 30
    path = tmp_path / "protocol.json"
    path.write_text(json.dumps(protocol), encoding="utf-8")
    monkeypatch.setattr(benchmark, "PROTOCOL", path)
    monkeypatch.setattr(benchmark, "RESULTS", tmp_path / "results")
    return protocol, data, rows


def test_loader_reads_values_and_refuses_a_changed_or_broken_file(tmp_path):
    data, rows = tmp_path / "d.arff", tiny_rows(20)
    expected = write_arff(data, rows)
    assert np.array_equal(benchmark.load(data, expected), rows)
    with pytest.raises(benchmark.BenchmarkError, match="hash"):
        benchmark.load(data, {**expected, "sha256": "0" * 64})
    with pytest.raises(benchmark.BenchmarkError, match="more rows"):
        benchmark.load(data, {**expected, "rows": 19})
    text = data.read_text(encoding="ascii")
    first = text.splitlines()[len(benchmark.COLUMNS) + 2]
    data.write_text(text.replace(first, "?" + first[first.index(","):]), encoding="ascii")
    with pytest.raises(benchmark.BenchmarkError, match="non-numeric value in row 1"):
        benchmark.load(data, expected)


def test_only_exact_duplicates_are_dropped():
    rows = tiny_rows(50)
    later_copy = rows[4].copy()
    later_copy[0] += 1
    kept = benchmark.drop_exact_duplicates(np.vstack([rows, rows[4], later_copy]))
    assert len(kept) == 51
    assert (np.diff(kept[:, 0]) >= 0).all()


def test_split_is_chronological_and_never_divides_a_second():
    rows = tiny_rows(400)
    rows[:, 0] = np.repeat(np.arange(40), 10)
    parts = benchmark.split(rows, [0.61, 0.2, 0.19])
    assert parts["train"][-1, 0] < parts["validation"][0, 0]
    assert parts["validation"][-1, 0] < parts["test"][0, 0]
    assert sum(len(part) for part in parts.values()) == 400


def test_time_is_not_a_feature():
    rows = tiny_rows(10)
    moved = rows.copy()
    moved[:, 0] += 5_000
    assert np.array_equal(benchmark.features(rows), benchmark.features(moved))
    assert benchmark.features(rows).shape[1] == 29


def test_selection_cannot_see_test_labels(tiny):
    protocol, data, rows = tiny
    before = benchmark.fit(protocol, data)
    first_test_second = before["splits"]["test"]["seconds"][0]
    flipped = rows.copy()
    late = flipped[:, 0] >= first_test_second
    flipped[late, 30] = 1 - flipped[late, 30]
    protocol["dataset"].update(write_arff(data, flipped))
    assert benchmark.fit(protocol, data) == before
    assert "fraud" not in before["splits"]["test"]


def test_the_test_period_is_scored_once_and_then_only_reproduced(tiny, capsys):
    _, data, _ = tiny
    run = ["--data", str(data)]
    assert benchmark.main(["test", *run]) == 2  # nothing selected yet
    assert benchmark.main(["fit", *run]) == 0
    assert benchmark.main(["test", *run]) == 0
    assert benchmark.main(["test", *run]) == 2
    saved = json.loads((benchmark.RESULTS / "test.json").read_text(encoding="utf-8"))
    capsys.readouterr()
    assert benchmark.main(["test", *run, "--reproduce"]) == 0
    assert json.loads(capsys.readouterr().out) == {"reproduced": True}
    policy, slices = saved["cost_policy"], saved["errors"]["by_amount"]
    assert policy["tp"] + policy["fn"] == saved["test"]["fraud"]
    assert sum(row["rows"] for row in slices) == saved["test"]["rows"]
    assert sum(row["caught"] for row in slices) == policy["tp"]
    assert sum(row["rows"] for row in saved["calibration"]["bins"]) == saved["test"]["rows"]


def test_a_protocol_change_after_selection_is_refused(tiny, capsys):
    protocol, data, _ = tiny
    assert benchmark.main(["fit", "--data", str(data)]) == 0
    protocol["costs"]["review"] = 1
    benchmark.PROTOCOL.write_text(json.dumps(protocol), encoding="utf-8")
    assert benchmark.main(["test", "--data", str(data)]) == 2
    assert "protocol changed" in capsys.readouterr().err


def test_cost_counts_every_alert_and_every_miss():
    labels = np.array([1, 1, 0, 0])
    counts = benchmark.confusion(np.array([True, False, True, False]), labels)
    assert (counts["tp"], counts["fp"], counts["fn"], counts["tn"]) == (1, 1, 1, 1)
    assert benchmark.total_cost(counts, 5, 100) == 110
