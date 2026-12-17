# Project Brief

## Prediction task and intended use

Predict the price (USD) of a diamond from its physical attributes. A client application sends one or more diamonds to the API and receives a predicted price for each, together with the model version and a request ID.

Intended use: demonstrate a production-style prediction service (validated input, authentication, containerised deployment). It is **not** a valuation or appraisal tool.

## Input contract

Each record has these fields. Unknown fields are rejected.

| Field | Type | Constraint |
|---|---|---|
| `carat` | number | greater than 0 and at most 6 |
| `cut` | string | one of `Fair`, `Good`, `Very Good`, `Premium`, `Ideal` |
| `color` | string | one of `D`, `E`, `F`, `G`, `H`, `I`, `J` |
| `clarity` | string | one of `I1`, `SI2`, `SI1`, `VS2`, `VS1`, `VVS2`, `VVS1`, `IF` |
| `depth` | number | total depth percentage; positive and within the range seen in training data (with margin) |
| `table` | number | table width percentage; positive and within the range seen in training data (with margin) |
| `x`, `y`, `z` | number | dimensions in mm; each greater than 0 |

A request contains between 1 and 100 records.

## Output contract

| Field | Meaning |
|---|---|
| `predictions` | List of predicted prices in USD, in the same order as the input records |
| `model_version` | Version of the model that produced the predictions |
| `request_id` | Unique ID for the request, also useful when reading server logs |

## Validation and baseline

- A random train/test split is used because rows are independent diamonds with no time order.
- Rows with impossible dimensions (zero in `x`, `y` or `z`) and duplicates are handled before training; the API rejects such inputs rather than guessing.
- Two baselines must be beaten on the test set: predicting the **median price**, and a **linear model using carat only**.
- The target (price) is right-skewed, so a log-transformed target is compared against a plain one.

## Metrics in plain language

- **MAE (mean absolute error):** on average, how many dollars the prediction is away from the true price.
- **RMSE (root mean squared error):** like MAE but penalises large misses more heavily; a much larger RMSE than MAE signals occasional big errors.

Both are reported in USD on the held-out test set.

## Acceptance criteria

1. The pipeline beats both baselines on MAE.
2. Predictions from the API equal predictions from local inference code on the same inputs.
3. Invalid requests (missing field, wrong type, out-of-range value, unknown category, extra field) return `422` with a message naming the field.
4. Missing or wrong API key returns `401`; `/health` needs no key.
5. If the model cannot be loaded, `/ready` and `/predict` return `503` with a clear message while `/health` stays `200`.
6. The Docker image builds and answers `/health` and `/predict`.
7. The service is deployed to one hosting environment and can be called by someone else using only the documentation.

## Limitations

See `LIMITATIONS.md`.

## Exclusions

Not included: high-availability infrastructure, load guarantees, Kubernetes, advanced security hardening, streaming, deep learning, and any guarantee of pricing accuracy.
