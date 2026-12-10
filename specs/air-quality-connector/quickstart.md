# CONN-AIR-QUALITY-CONNECTOR — Quickstart

Governing spec: [spec.md](spec.md). The served proof is `tests/test_api_client.py::test_station_observations_reads_its_endpoints`.

## Configure

1. Install the package with `uv sync`.
2. Set `AIR_QUALITY_BASE_URL` to the OpenAQ API base URL.
3. Set `OPENAQ_API_KEY` to the account key to serve the station-observations read. The SDK sends it as the `X-API-Key` header. Without a usable key that read refuses `OPENAQ_KEY_UNAVAILABLE`; the bundled reference reads and resources work keyless.

## Serve

The console script `air-quality-connector` starts the connector. It serves `air_quality_connector_get_station_observations`, `air_quality_connector_get_eea_bands` and `air_quality_connector_get_epa_breakpoints`. It also serves the resources `reference://eea-bands` and `reference://epa-breakpoints`.

## Prove

Run `uv run pytest -q tests/test_api_client.py`. The tests use a mock HTTP client and need no network or key.
