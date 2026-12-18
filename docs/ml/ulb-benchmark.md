# Fraud benchmark on real card transactions (ulb1)

December 18, 2026. An offline experiment on public data. It is separate from the synthetic
p1 model, its numbers can't be compared with p1's, and the application doesn't use it.

## Result

Gradient boosting ranked fraud best on the later test period, with an average precision of
**0.794** (95% interval 0.670 to 0.893). Balanced logistic regression reached 0.744. The
difference could be noise: its interval runs from -0.016 to 0.112, which includes zero.
With only 74 fraud cases in the test period, this data can't show that boosting is better.

| Candidate | Validation AP | Test AP | Fraud caught in the top 100 alerts |
| --- | --- | --- | --- |
| Rule: largest amount first | 0.002 | 0.001 | 0 of 74 |
| Rule: most unusual features first | 0.024 | 0.048 | 0 of 74 |
| Logistic regression | 0.624 | 0.695 | 55 of 74 |
| Logistic regression, balanced (reference) | 0.753 | 0.744 | **59 of 74** |
| Gradient boosting, unweighted | 0.070 | 0.027 | 2 of 74 |
| Gradient boosting, small | 0.779 | 0.788 | **59 of 74** |
| **Gradient boosting, balanced (selected)** | **0.780** | **0.794** | 58 of 74 |

AP is average precision. A random ranking would score about 0.0013, the fraud rate. At 100
alerts, the selected model caught one fewer fraud than the reference.

The reasonable choice for a real team would be the logistic regression: it's simpler, easier
to explain and not shown to be worse. The table keeps the protocol's selection.

## Data and method

The [ULB / Worldline dataset](../data/external-dataset-register.md) holds 284,807 real,
anonymized card transactions from two days, 492 of them fraud.

| Period | Rows | Fraud | Hours |
| --- | --- | --- | --- |
| Train | 170,235 | 342 | 0 to 33.4 |
| Validation | 56,745 | 57 | 33.4 to 40.3 |
| Test | 56,746 | 74 | 40.3 to 48.0 |

- **Fixed in advance.** The [protocol](../../experiments/ulb_creditcard/protocol.json) and code
  were committed at `d695e51` before any model was fitted. The test period was then scored once.
- **Split by time.** Rows from the same second stay together.
- **Duplicates.** 1,081 exact copies were dropped. A further 8,063 rows repeat features at
  another time and were kept. Removing the 1,720 test rows that match an earlier row changed
  no candidate's average precision by more than 0.001.
- **Inputs.** The 28 published components and log amount. Time is used only for the split.
- **Selection.** The highest validation average precision won. Seven candidates were tried,
  with no tuning search.
- **Uncertainty.** 1,000 resamples of 46 ten-minute blocks, because the data has no account
  ids. Only 28 blocks contain fraud, so the intervals are rough.

## Choosing who to review

These costs are **assumptions**, not figures from a bank: 5 per review and 100 per missed
fraud. They imply flagging any transaction with at least a 5% calibrated fraud probability.

| At that threshold | Alerts | Fraud caught | False alarms | Missed | Assumed cost |
| --- | --- | --- | --- | --- | --- |
| Selected model | 75 | 57 | 18 | 17 | 2,075 |
| Reference, same number of alerts | 75 | 55 | 20 | 19 | 2,275 |
| Flag nothing | 0 | 0 | 0 | 74 | 7,400 |

The other 56,654 legitimate transactions were left alone. The choice depends on the costs:

| Missed-fraud cost | Threshold | Alerts | Fraud caught | Selected cost | Reference cost |
| --- | --- | --- | --- | --- | --- |
| 50 | 10% | 65 | 55 | 1,275 | 1,475 |
| 250 | 2% | 97 | 58 | 4,485 | **4,235** |

When a missed fraud costs 250, the reference is cheaper.

## Calibration

Scores were rescaled with a two-parameter fit on validation data. Overall the result was
close: the model expected 70.3 fraud cases and there were 74. The middle was weak, though.

| Predicted probability | Rows | Average predicted | Fraud observed |
| --- | --- | --- | --- |
| 0 to 0.1% | 55,426 | 0.016% | 9 (0.016%) |
| 0.1% to 1% | 1,185 | 0.2% | 5 (0.4%) |
| 1% to 5% | 60 | 1.9% | 3 (5.0%) |
| 5% to 20% | 13 | 9.3% | 3 (23.1%) |
| 20% to 50% | 3 | 34.6% | 1 (33.3%) |
| 50% to 80% | 7 | 65.0% | 3 (42.9%) |
| 80% to 100% | 52 | 97.7% | 50 (96.2%) |

Between 0.1% and 20% the model expected about 5 fraud cases and 11 occurred. The 5% review
threshold sits in that range, so it is less reliable than the totals suggest. The Brier score
was 0.00043, against 0.00130 for always predicting the training fraud rate.

## Where it fails

| Amount | Fraud | Caught | False alarms |
| --- | --- | --- | --- |
| Under 1 | 20 | 19 | 8 |
| 1 to 10 | 24 | 17 | 6 |
| 10 to 100 | 15 | 11 | 0 |
| 100 to 500 | 11 | 8 | 1 |
| 500 and over | 4 | 2 | 3 |

- **Some fraud looks completely normal.** 9 of the 17 missed cases scored below 0.1%.
  No sensible threshold would catch them.
- **It catches small fraud better than large.** It found 57 of 74 cases (77%) but only
  5,091.62 of the 7,727.67 in fraud value (66%). A model that weighs amounts might help.
- **False alarms cluster.** 8 of the 18 came from hour 46 to 47. Two days aren't enough to
  tell whether that repeats.
- **Unweighted boosting failed** with the same settings apart from class weights. It failed on
  validation too. The cause was not investigated.

## Limits

- Two days from one source can't show drift, seasonality or performance at another bank.
- The inputs are anonymized components. The publisher may have computed them over all rows,
  including the test period, and that can't be checked.
- There are no account ids, so one card may appear in both training and test data.
- The publisher doesn't say when each fraud label became known. Real labels arrive late.
- Validation data was used for selection and calibration, with only 57 fraud cases.
- The test period is now used. Any new idea needs new data for a fair test.

## Reproduce

Download the file named in the [register](../data/external-dataset-register.md), then run:

```powershell
uv run --locked python -m experiments.ulb_creditcard.benchmark fit --data <creditcard.arff> --reproduce
uv run --locked python -m experiments.ulb_creditcard.benchmark test --data <creditcard.arff> --reproduce
```

Full results: [selection](../../experiments/ulb_creditcard/results/selection.json) and
[test](../../experiments/ulb_creditcard/results/test.json). They hold totals only, never
dataset rows. The [tests](../../tests/ml/test_ulb_benchmark.py) use a small synthetic file.

Data: Machine Learning Group, Université Libre de Bruxelles, and Worldline, under the
licenses recorded in the register.
