"""Fraud benchmark on the public ULB card dataset. Separate from the synthetic p1 model.

    python -m experiments.ulb_creditcard.benchmark inspect --data FILE
    python -m experiments.ulb_creditcard.benchmark fit --data FILE
    python -m experiments.ulb_creditcard.benchmark test --data FILE [--reproduce]

`inspect` reads schema, gaps and duplicates and fits nothing. `fit` uses the training and
validation periods only. `test` scores the test period once; later runs can only reproduce it.
Outputs hold aggregates, never dataset rows.
"""
import argparse
import hashlib
import json
import platform
import sys
from pathlib import Path

import numpy as np
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

HERE = Path(__file__).resolve().parent
PROTOCOL = HERE / "protocol.json"
RESULTS = HERE / "results"
COLUMNS = ["Time", *(f"V{i}" for i in range(1, 29)), "Amount", "Class"]
TIME, AMOUNT, LABEL = 0, 29, 30


class BenchmarkError(Exception):
    pass


def file_sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load(path: Path, expected: dict) -> np.ndarray:
    """Stream the ARFF file once, checking its hash, header, row count and every value."""
    rows = np.empty((expected["rows"], len(COLUMNS)))
    digest, header, count, in_data = hashlib.sha256(), [], 0, False
    with open(path, "rb") as source:
        for raw in source:
            digest.update(raw)
            line = raw.decode("ascii").strip()
            if not line or line.startswith("%"):
                continue
            if not in_data:
                if line.lower().startswith("@attribute"):
                    header.append(line.split()[1])
                elif line.lower() == "@data":
                    in_data = True
                    if header != COLUMNS:
                        raise BenchmarkError("unexpected columns")
                continue
            cells = line.split(",")
            if len(cells) != len(COLUMNS) or cells[LABEL] not in ("'0'", "'1'"):
                raise BenchmarkError(f"malformed data row {count + 1}")
            if count == len(rows):
                raise BenchmarkError("more rows than the protocol expects")
            cells[LABEL] = cells[LABEL][1]
            try:
                rows[count] = [float(cell) for cell in cells]
            except ValueError:
                raise BenchmarkError(f"missing or non-numeric value in row {count + 1}") from None
            count += 1
    if digest.hexdigest() != expected["sha256"]:
        raise BenchmarkError("dataset hash does not match the protocol")
    if count != expected["rows"] or not np.isfinite(rows).all():
        raise BenchmarkError("row count or values do not match the protocol")
    return rows


def drop_exact_duplicates(rows: np.ndarray) -> np.ndarray:
    """Keep the first copy of rows equal in every column, then order by time (stable)."""
    _, first = np.unique(rows, axis=0, return_index=True)
    kept = rows[np.sort(first)]
    return kept[np.argsort(kept[:, TIME], kind="stable")]


def split(rows: np.ndarray, fractions: list[float]) -> dict[str, np.ndarray]:
    """Chronological split. Rows in the same second always stay on the same side."""
    times = rows[:, TIME]
    train_end = times[int(len(rows) * fractions[0])]
    test_start = times[int(len(rows) * (fractions[0] + fractions[1]))]
    parts = {
        "train": rows[times < train_end],
        "validation": rows[(times >= train_end) & (times < test_start)],
        "test": rows[times >= test_start],
    }
    if not all(len(part) for part in parts.values()):
        raise BenchmarkError("a split is empty")
    return parts


def features(rows: np.ndarray) -> np.ndarray:
    """V1 to V28 and log amount. Time is used to split, never as an input."""
    return np.column_stack([rows[:, 1:AMOUNT], np.log1p(rows[:, AMOUNT])])


def fit_scorer(candidate: dict, train: np.ndarray, seed: int):
    """Return a function from rows to a ranking score (log-odds for the learned models)."""
    kind, params = candidate["kind"], candidate.get("params", {})
    if kind == "amount_rule":
        return lambda rows: rows[:, AMOUNT]
    if kind == "outlier_rule":  # uses training feature spread, never labels
        mean, spread = train[:, 1:AMOUNT].mean(0), train[:, 1:AMOUNT].std(0)
        return lambda rows: (((rows[:, 1:AMOUNT] - mean) / spread) ** 2).sum(1)
    if kind == "logistic_regression":
        model = make_pipeline(StandardScaler(), LogisticRegression(**params))
    elif kind == "hist_gradient_boosting":
        model = HistGradientBoostingClassifier(random_state=seed, early_stopping=False, **params)
    else:
        raise BenchmarkError(f"unknown candidate kind {kind}")
    model.fit(features(train), train[:, LABEL].astype(int))
    return lambda rows: model.decision_function(features(rows))


def fit_calibrator(scores: np.ndarray, labels: np.ndarray):
    """Platt scaling: two parameters, chosen because validation has few fraud rows."""
    center, scale = scores.mean(), scores.std() or 1.0
    model = LogisticRegression(C=1e6, max_iter=2000)
    model.fit(((scores - center) / scale)[:, None], labels)
    return lambda values: model.predict_proba(((values - center) / scale)[:, None])[:, 1]


def rounded(value) -> float:
    return round(float(value), 6)


def confusion(flagged: np.ndarray, labels: np.ndarray) -> dict:
    tp = int((flagged & (labels == 1)).sum())
    fp = int((flagged & (labels == 0)).sum())
    fn = int((~flagged & (labels == 1)).sum())
    return {"flagged": tp + fp, "tp": tp, "fp": fp, "fn": fn, "tn": len(labels) - tp - fp - fn,
            "precision": rounded(tp / (tp + fp)) if tp + fp else None,
            "recall": rounded(tp / (tp + fn)) if tp + fn else None}


def total_cost(counts: dict, review: float, missed: float) -> float:
    return counts["flagged"] * review + counts["fn"] * missed


def top_k(scores: np.ndarray, k: int) -> np.ndarray:
    flagged = np.zeros(len(scores), dtype=bool)
    flagged[np.argsort(-scores, kind="stable")[:k]] = True
    return flagged


def calibration_table(probabilities: np.ndarray, labels: np.ndarray, edges: list[float]) -> list:
    table = []
    bins = np.clip(np.digitize(probabilities, edges[1:-1]), 0, len(edges) - 2)
    for index in range(len(edges) - 1):
        inside = bins == index
        table.append({"from": edges[index], "to": edges[index + 1], "rows": int(inside.sum()),
                      "fraud": int(labels[inside].sum()),
                      "mean_predicted": rounded(probabilities[inside].mean()) if inside.any() else None,
                      "observed_rate": rounded(labels[inside].mean()) if inside.any() else None})
    return table


def bootstrap(scores: dict[str, np.ndarray], labels: np.ndarray, times: np.ndarray,
              selected: str, reference: str, spec: dict) -> dict:
    """Resample time blocks, because nearby transactions are not independent."""
    _, block = np.unique(times // spec["block_seconds"], return_inverse=True)
    blocks = block.max() + 1
    rng = np.random.default_rng(spec["seed"])
    draws, skipped = {name: [] for name in scores}, 0
    for _ in range(spec["replicates"]):
        weight = np.bincount(rng.integers(0, blocks, blocks), minlength=blocks)[block]
        if not (weight * labels).any():
            skipped += 1
            continue
        for name, values in scores.items():
            draws[name].append(average_precision_score(labels, values, sample_weight=weight))
    low, high = spec["interval"]

    def interval(values):
        return [rounded(value) for value in np.quantile(values, [low, high])]

    return {"blocks": int(blocks), "blocks_with_fraud": len(np.unique(block[labels == 1])),
            "replicates": spec["replicates"], "skipped": skipped,
            "average_precision": {name: interval(values) for name, values in draws.items()},
            "selected_minus_reference": {
                "reference": reference,
                "interval": interval(np.array(draws[selected]) - np.array(draws[reference]))}}


def band_table(values, edges, labels, flagged) -> list:
    table = []
    for low, high in zip(edges[:-1], edges[1:]):
        inside = (values >= low) & (values < high if high is not None else True)
        table.append({"from": low, "to": high, "rows": int(inside.sum()),
                      "fraud": int(labels[inside].sum()),
                      "caught": int((flagged & inside & (labels == 1)).sum()),
                      "false_alarms": int((flagged & inside & (labels == 0)).sum())})
    return table


def prepare(protocol: dict, data: Path) -> dict[str, np.ndarray]:
    return split(drop_exact_duplicates(load(data, protocol["dataset"])), protocol["split"]["fractions"])


def inspect(protocol: dict, data: Path) -> dict:
    rows = load(data, protocol["dataset"])
    unique = drop_exact_duplicates(rows)
    same_features = np.unique(unique[:, 1:LABEL], axis=0)
    with_label = np.unique(unique[:, 1:], axis=0)
    return {"rows": len(rows), "missing_values": 0, "exact_duplicates_dropped": len(rows) - len(unique),
            "rows_kept": len(unique), "kept_rows_repeating_features_at_another_time":
            len(unique) - len(same_features), "feature_sets_with_both_labels":
            len(with_label) - len(same_features)}


def fit(protocol: dict, data: Path) -> dict:
    parts = prepare(protocol, data)
    train, validation = parts["train"], parts["validation"]
    labels = validation[:, LABEL].astype(int)
    scores = {}
    for candidate in protocol["candidates"]:
        scores[candidate["name"]] = fit_scorer(candidate, train, protocol["seed"])(validation)
    ap = {name: rounded(average_precision_score(labels, values)) for name, values in scores.items()}
    names = [candidate["name"] for candidate in protocol["candidates"]]
    baselines = [c["name"] for c in protocol["candidates"] if c["kind"] != "hist_gradient_boosting"]
    selected = max(names, key=ap.get)  # the earlier candidate wins an exact tie
    return {
        "protocol_sha256": file_sha256(PROTOCOL),
        "splits": {
            "train": {"rows": len(train), "fraud": int(train[:, LABEL].sum()),
                      "seconds": [int(train[0, TIME]), int(train[-1, TIME])]},
            "validation": {"rows": len(validation), "fraud": int(labels.sum()),
                           "seconds": [int(validation[0, TIME]), int(validation[-1, TIME])]},
            # No fraud count: test labels are not used before the test command.
            "test": {"rows": len(parts["test"]),
                     "seconds": [int(parts["test"][0, TIME]), int(parts["test"][-1, TIME])]}},
        "validation_average_precision": ap,
        "selected": selected,
        "reference": max((name for name in baselines if name != selected), key=ap.get),
        "environment": {"python": platform.python_version(), "numpy": np.__version__,
                        "scikit_learn": sklearn.__version__, "platform": platform.system()},
    }


def test(protocol: dict, data: Path, selection: dict) -> dict:
    parts = prepare(protocol, data)
    validation, held_out = parts["validation"], parts["test"]
    labels = held_out[:, LABEL].astype(int)
    scores, val_scores = {}, {}
    for candidate in protocol["candidates"]:
        score = fit_scorer(candidate, parts["train"], protocol["seed"])
        val_scores[candidate["name"]], scores[candidate["name"]] = score(validation), score(held_out)
    val_labels = validation[:, LABEL].astype(int)
    for name, value in selection["validation_average_precision"].items():
        if rounded(average_precision_score(val_labels, val_scores[name])) != value:
            raise BenchmarkError(f"{name} does not match its frozen validation result")
    selected, reference = selection["selected"], selection["reference"]
    raw = scores[selected]
    calibrate = fit_calibrator(val_scores[selected], val_labels)
    probabilities = calibrate(raw)
    costs = protocol["costs"]

    def policy(missed: float) -> dict:
        threshold = costs["review"] / missed
        counts = confusion(probabilities >= threshold, labels)
        k = counts["flagged"]
        others = {name: confusion(top_k(scores[name], k), labels)
                  for name in scores if name != selected}
        return {"missed_fraud_cost": missed, "threshold": rounded(threshold), **counts,
                "cost": total_cost(counts, costs["review"], missed),
                "cost_if_nothing_is_flagged": int(labels.sum()) * missed,
                "same_number_of_alerts": {name: {"tp": c["tp"], "fp": c["fp"], "fn": c["fn"],
                                                 "cost": total_cost(c, costs["review"], missed)}
                                          for name, c in others.items()}}

    main_policy = policy(costs["missed_fraud"])
    flagged = probabilities >= main_policy["threshold"]
    hours = held_out[:, TIME] / 3600
    edges = protocol["calibration"]["bin_edges"]
    uncalibrated = 1 / (1 + np.exp(-raw)) if "rule" not in selected else None
    earlier = {row.tobytes() for part in (parts["train"], validation) for row in part[:, 1:LABEL]}
    repeated = np.array([row.tobytes() in earlier for row in held_out[:, 1:LABEL]])
    fraud_amount = held_out[:, AMOUNT] * labels
    return {
        "protocol_sha256": selection["protocol_sha256"],
        "selected": selected,
        "test": {"rows": len(labels), "fraud": int(labels.sum()),
                 "fraud_rate": rounded(labels.mean())},
        "candidates": {name: {
            "validation_average_precision": selection["validation_average_precision"][name],
            "test_average_precision": rounded(average_precision_score(labels, values)),
            "test_roc_auc": rounded(roc_auc_score(labels, values)),
            f"top_{protocol['top_k']}": confusion(top_k(values, protocol["top_k"]), labels)}
            for name, values in scores.items()},
        "uncertainty": bootstrap({name: scores[name] for name in (selected, reference)}, labels,
                                 held_out[:, TIME], selected, reference, protocol["uncertainty"]),
        "without_repeated_features": {
            "rows_removed": int(repeated.sum()), "fraud_removed": int(labels[repeated].sum()),
            "test_average_precision": {
                name: rounded(average_precision_score(labels[~repeated], values[~repeated]))
                for name, values in scores.items()}},
        "calibration": {
            "brier_calibrated": rounded(brier_score_loss(labels, probabilities)),
            "brier_uncalibrated": None if uncalibrated is None else
            rounded(brier_score_loss(labels, uncalibrated)),
            "brier_constant_training_rate": rounded(brier_score_loss(
                labels, np.full(len(labels), parts["train"][:, LABEL].mean()))),
            "log_loss_calibrated": rounded(log_loss(labels, probabilities)),
            "expected_fraud": rounded(probabilities.sum()),
            "bins": calibration_table(probabilities, labels, edges)},
        "cost_policy": main_policy,
        "cost_sensitivity": [policy(missed) for missed in costs["sensitivity_missed_fraud"]],
        "errors": {
            "by_amount": band_table(held_out[:, AMOUNT], protocol["error_slices"]["amount_edges"],
                                    labels, flagged),
            "by_hour": band_table(hours, [*range(int(hours[0]), int(hours[-1]) + 2)], labels, flagged),
            "fraud_amount_total": round(float(fraud_amount.sum()), 2),
            "fraud_amount_caught": round(float(fraud_amount[flagged].sum()), 2)},
    }


def write_new(path: Path, record: dict) -> None:
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as out:
        out.write(json.dumps(record, indent=2) + "\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=["inspect", "fit", "test"])
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--reproduce", action="store_true")
    args = parser.parse_args(argv)
    selection_path, test_path = RESULTS / "selection.json", RESULTS / "test.json"
    protocol = json.loads(PROTOCOL.read_text(encoding="utf-8"))
    try:
        if args.command == "inspect":
            print(json.dumps(inspect(protocol, args.data), indent=2))
            return 0
        path = selection_path if args.command == "fit" else test_path
        if path.exists() != args.reproduce:
            raise BenchmarkError(f"{path.name} exists; use --reproduce" if path.exists()
                                 else f"{path.name} does not exist yet")
        if args.command == "fit":
            record = fit(protocol, args.data)
        else:
            if not selection_path.exists():
                raise BenchmarkError("run fit first")
            selection = json.loads(selection_path.read_text(encoding="utf-8"))
            if selection["protocol_sha256"] != file_sha256(PROTOCOL):
                raise BenchmarkError("the protocol changed after selection")
            record = test(protocol, args.data, selection)
        if args.reproduce:
            saved = json.loads(path.read_text(encoding="utf-8"))
            same = {**record, "environment": None} == {**saved, "environment": None}
            print(json.dumps({"reproduced": same}))
            return 0 if same else 1
        write_new(path, record)
        print(json.dumps(record, indent=2))
        return 0
    except (BenchmarkError, OSError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
