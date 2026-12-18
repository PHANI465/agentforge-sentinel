# Where the p1 model fails

December 18, 2026. This page uses only the published p1 test results. Nothing was retrained
or rescored. All data is synthetic: 18,597 test transactions, 109 of them fraud.

At 15 alerts a day, the model raised 510 alerts. It caught 101 fraud cases, missed 8 and
raised 409 false alarms.

## The main findings

1. **Most of the low precision comes from the alert budget.** Only 109 fraud cases existed, so
   510 alerts could never be more than 21.4% correct. The model reached 19.8%.
2. **Rupee transactions cause too many false alarms.** They are 22% of the rows and 44% of the
   false alarms (181 of 409).
3. **Unusual but honest behavior gets flagged.** It is 0.5% of the rows and 16% of the false
   alarms (65 of 409).
4. **The scores are not probabilities.** Fraud in the lowest score band was about 29 times more
   common than the average score there suggests.

## By scenario

| Scenario | Rows | Flagged | Result |
| --- | --- | --- | --- |
| Account takeover (fraud) | 33 | 31 | 2 missed |
| Card testing (fraud) | 42 | 37 | 5 missed |
| Mule cash-out (fraud) | 34 | 33 | 1 missed |
| Micro-payments (honest) | 76 | 47 | 62% false alarms |
| Payday burst (honest) | 21 | 14 | 67% false alarms |
| Large purchase (honest) | 5 | 4 | 80% false alarms |
| Ordinary (honest) | 18,386 | 344 | 1.9% false alarms |

Card testing accounts for 5 of the 8 misses. It means many small charges in a row, which is
also what honest micro-payments look like. The two may be hard to separate with the current
features, but the published results can't confirm that.

## By recent activity

| Transactions in the past 24 hours | Fraud caught | False alarms | Precision |
| --- | --- | --- | --- |
| 0 | 5 of 7 | 144 | 3.4% |
| 1 or 2 | 28 of 30 | 182 | 13.3% |
| 3 or more | 68 of 72 | 83 | 45.0% |

The model is most useful once an account has recent history. With none, about 29 of every 30
alerts are wrong.

## By currency

| Currency | Rows | Fraud caught | False alarms | False alarm rate |
| --- | --- | --- | --- | --- |
| USD | 10,360 | 50 of 50 | 149 | 1.4% |
| INR | 4,080 | 20 of 23 | 181 | 4.5% |
| GBP | 3,056 | 20 of 24 | 46 | 1.5% |
| JPY | 1,101 | 11 of 12 | 33 | 3.0% |

The likely cause is the amount input. It uses each currency's smallest unit, so a rupee amount
looks about 83 times larger than the same value in dollars. No experiment has tested this yet.

## By week

| Test week | Fraud | Caught | Alerts | Precision |
| --- | --- | --- | --- | --- |
| 1 | 21 | 17 | 105 | 16.2% |
| 2 | 13 | 13 | 105 | 12.4% |
| 3 | 9 | 9 | 105 | 8.6% |
| 4 | 46 | 42 | 105 | 40.0% |
| 5 (6 days) | 20 | 20 | 90 | 22.2% |

In week 3 the model caught everything and still had the worst precision, because the budget
was fixed and little fraud occurred. A score threshold chosen on validation did slightly
better overall: 102 caught with 340 false alarms, from 442 alerts.

## Calibration

| Score | Rows | Average score | Fraud rate |
| --- | --- | --- | --- |
| 0 to 0.1 | 18,496 | 0.00006 | 0.16% (30 cases) |
| 0.1 to 0.9 | 29 | | 2 to 6 rows per band, too few to judge |
| 0.9 to 1.0 | 72 | 0.99 | 89% (64 cases) |

The model separates cases well but says little in between. 30 of the 109 fraud cases scored
below 0.1, so a cutoff that looks sensible, such as 0.5, would miss them. Use the scores to
rank, not to state a chance of fraud.

## How sure can we be?

With 109 fraud cases, one case moves the catch rate by almost one point. The 95% interval
for average precision is 0.697 to 0.914. Most groups above hold fewer than 50 fraud cases, so
treat them as leads. It is also a single synthetic world with fraud patterns designed to be
learnable.

## What I would try next

1. Convert amounts to a common currency, and check whether the rupee false alarms fall.
2. Add features that separate card testing from micro-payments, such as the number of
   different merchants. The generator would need merchants first.
3. Calibrate the scores on validation data.
4. Repeat over several generator seeds to see how much the results move.

Each needs a new protocol and a new test period. This one has now been studied, so tuning
against it would give a flattering score.

Sources: [slices](../../evals/ml/p1/slices.csv), [score bands](../../evals/ml/p1/reliability.csv),
[test report](../../evals/ml/p1/report.md) and [model card](model-card.md).
