# Deployment Guide

The service is a standard Docker container, so any host that runs container images and can inject environment variables will work.

## Environment variables

| Variable | Required | Purpose |
|---|---|---|
| `MODEL_PATH` | yes | Path to the saved pipeline inside the container (default in `.env.example`) |
| `API_KEYS` | yes | Comma-separated list of accepted API keys. Never commit real keys |
| `LOG_LEVEL` | no | `DEBUG`, `INFO` (default), `WARNING`, `ERROR` |
| `PORT` | no | Port to listen on; many hosts set it automatically (default 8000) |

## Build and run locally with Docker

```bash
python scripts/train_model.py                     # creates the model under models/
docker build -t diamond-api:1 .
# -p host:container maps ports; -e sets environment variables inside the container
docker run --rm -p 8000:8000 \
  -e API_KEYS=local-test-key \
  -e MODEL_PATH=models/diamond_pipeline.joblib \
  diamond-api:1
curl http://127.0.0.1:8000/health
python scripts/client_example.py
```

The image contains the code and the saved model, but no secrets. The Python and scikit-learn versions inside the image must match those used for training, because a saved scikit-learn pipeline only loads reliably in the same version.

## Deploy

1. Choose a container host and check its current limits (idle behaviour, memory, whether a payment card is required).
2. Deploy the image (or connect the repository so the host builds the Dockerfile).
3. Set `API_KEYS`, `MODEL_PATH` and `LOG_LEVEL` in the host's environment-variable settings.
4. Configure the health-check path as `/health`.
5. Make sure the app listens on the port the host provides (`PORT`).

## Verify the deployment

```bash
export API_URL="https://<your-service-url>"
export API_KEY="<your-key>"
curl -i "$API_URL/health"          # expect 200
curl -i "$API_URL/ready"           # expect 200 and the model version
python scripts/client_example.py   # one valid and one invalid request
```

Expected: valid request → `200` with predictions; invalid request → `422`; missing key → `401`.

## Read logs

- Hosted: use the platform's log viewer or CLI.
- Local container: `docker logs <container-name>` (add `-f` to follow).

Logs contain the request ID, status code, duration and number of records, never request bodies or keys. Search by `request_id` to follow a single request.

## Restart a failed service

1. Check `/health` and `/ready`, then read the most recent logs.
2. Restart the service from the host's dashboard/CLI (locally: `docker restart <container-name>`).
3. If it fails again, check environment variables first (`MODEL_PATH`, `API_KEYS`), then the image build.
4. Verify with `/ready` and a test prediction.

## Rotate an API key

1. Generate a new random key.
2. Add it to `API_KEYS` next to the existing one and redeploy.
3. Move clients to the new key and confirm they work.
4. Remove the old key from `API_KEYS` and redeploy; confirm the old key now returns `401`.
