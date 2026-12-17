# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| `401 unauthorized` | Missing or wrong `X-API-Key` header, or the server's `API_KEYS` does not contain the key | Send the header exactly as `X-API-Key`; compare with the server's `API_KEYS` setting |
| `422 validation_error` | Field missing, wrong type, out of range, unknown category, or extra field | Read `detail` — it names the field; compare with `API.md` |
| `503 model_unavailable` on `/ready` and `/predict`, but `/health` is 200 | Model file not found or failed to load | Check `MODEL_PATH`, confirm the model file is inside the image/container, and read the startup log line for the exact error |
| Warning or error about scikit-learn versions at startup | Image uses a different scikit-learn version than training | Pin the same version in `requirements.txt`, rebuild the image, or retrain in the image's environment |
| Container exits immediately | Missing environment variable or import error | Run `docker logs <container>` and read the first error |
| `Connection refused` when calling `localhost` | Port not published or app listening on the wrong interface | Run with `-p 8000:8000`; the app must bind to `0.0.0.0` inside the container |
| Works locally, fails on the host | Port mismatch or missing environment variables | Make the app use `PORT`; check variables in the host's settings |
| First request after idle is very slow or times out | Host paused the idle service (cold start) | Retry after a few seconds; use a client timeout; consider a host tier that stays awake |
| Predictions differ from local results | Different model version or library version | Compare `model_version` in the response with the local model's metadata; run the parity test |
| `500 internal_error` | Unexpected failure | Find the `request_id` in the logs and read the traceback |
