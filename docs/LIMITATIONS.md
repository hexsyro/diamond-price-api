# Supported Input and Limitations

## Supported input

- Fields, types and allowed values are listed in `PROJECT_BRIEF.md` and `API.md`.
- Categorical values must exactly match the allowed spellings (case-sensitive).
- Numeric values must fall inside the validated ranges. Inputs outside those ranges are rejected, not extrapolated.
- 1–100 records per request.

## Model limitations

- **Trained on a single historical dataset.** Prices reflect that dataset's market and currency value, not today's.
- **Not a valuation tool.** Predictions are statistical estimates and may be far from real market prices, especially for unusual stones.
- **Accuracy is not guaranteed.** Reported MAE/RMSE describe a held-out test set from the same dataset.
- **Only the listed attributes are used.** Factors such as certification, fluorescence or market conditions are not captured.

## Service limitations

- **Static API keys** with no per-key quotas or rate limiting.
- **TLS is provided by the host**, not by the application.
- **No persistent storage.** The service keeps no request history.
- **Cold starts.** Some hosting tiers pause idle services, so the first request after a pause can be slow.
- **Single model version per deployment.** Changing models means redeploying.
- **Library-version coupling.** The saved pipeline must be loaded with the scikit-learn version it was created with.
- **Single instance.** No high availability, load balancing or autoscaling.
