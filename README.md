# air-quality-connector

![GitHub last commit](https://img.shields.io/github/last-commit/Knuckles-Team/air-quality-connector)

> MCP connector for the OpenAQ air-quality observations.

## Overview

The SDK serves everything over MCP: tools, prompts, skills, ontology resources and the data-source declaration (`connector://resources`).

The EEA European Air Quality Index bands and the US EPA AQI breakpoints are
static reference data — no runtime read from the EEA or the EPA — bundled as
JSON documents in the package and served as read tools beside the
observations; `air_quality_connector/tools.py` declares the same documents as MCP
data resources, so the connector accounts for its whole surface with at least
one declared data resource. AQI computation is not the connector's job: the
connector serves the raw observations and the reference facts, and the index
is computed engine-side from the EPA breakpoints.

Air-quality observations have no class in the medulla geospatial-v1
vocabulary — they stay environment-v1 territory — so the connector declares
no ingest stream, never redeclares a domain class, models air quality only
(never people), and leaves bounded sweeps, durable receipts and the
retention window to the SDK and the engine. Licences ride the evidence
spine: the OpenAQ terms, with the originating network's licence named per
station; the EEA bands are CC BY 4.0; the EPA breakpoints are U.S. public
domain. See `specs/air-quality-connector/`.

## Tools

The SDK serves one tool per `Api` method of `air_quality_connector/api_client.py`, named `<prefix>_<method>`. Every tool is read-only.

| Tool | What it does |
|---|---|
| `air_quality_connector_get_eea_bands` | Read the bundled EEA European Air Quality Index bands (no network). |
| `air_quality_connector_get_epa_breakpoints` | Read the bundled US EPA AQI breakpoints (no network). |
| `air_quality_connector_get_station_observations` | GET /v3/locations?bbox=... then GET /v3/locations/{id}/latest: read the station observations of a bounding box. |

Data resources served beside the tools: `reference://eea-bands`, `reference://epa-breakpoints`.

## Data sources

This connector declares no ingest stream; its surface is the tools above. The reason is stated in `air_quality_connector/connector_sources.py` and in the spec.

## Installation

The connector is not on a package index yet, so install it from the repository.

```bash
pip install "air-quality-connector @ git+https://github.com/Knuckles-Team/air-quality-connector"
air-quality-connector --transport stdio
```

For HTTP, `air-quality-connector --transport streamable-http --host 0.0.0.0 --port 8000`. The connector is also published as a container image by the shared release pipeline.

## Configuration

| Variable | Kind |
|---|---|
| `AIR_QUALITY_BASE_URL` | Endpoint |
| `OPENAQ_API_KEY` | Credential (server-side only) |

`AIR_QUALITY_BASE_URL` — the OpenAQ v3 base (e.g.
`https://api.openaq.org`) and `OPENAQ_API_KEY` — the free private-account
key OpenAQ v3 requires (GEV reads the same endpoints through a local proxy
with that key; the SDK sends it as the `X-API-Key` header).

Transport, auth, TLS profile, retries and credential rotation are SDK components; see the scion-sdk documentation for the inherited `SCION_*` and `MCP_*` variables.

## Specifications

Every behavior is a row in `specs/air-quality-connector/` with a bound test (`specs/README.md` indexes the specs). Status is computed, never written.

## Development

```bash
uv sync --all-extras
uv run pytest
pre-commit run --all-files
```

`AGENTS.md` holds the contributor guidance, the spec-driven flow and the release steps (bump first, tag last).

## License

MIT. See `LICENSE`.
