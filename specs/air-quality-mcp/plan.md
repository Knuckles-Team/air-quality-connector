# CONN-AIR-QUALITY-MCP — Plan

## Architecture

`air_quality_mcp/api_client.py` holds one method per OpenAQ operation: the
station-observations read with the bounding-box form guard and the
acquisition-limit refusal, and the two bundled reference reads that ship with
the package. `air_quality_mcp/auth.py` builds the client from SDK components
(`ApiKey` — OpenAQ v3 needs the free private-account key as the `X-API-Key`
header). `air_quality_mcp/connector_sources.py` declares no ingest stream.
`air_quality_mcp/tools.py` is the connector's own registrar module: it declares
the bundled reference documents as MCP data resources with `@<server>.resource`,
the connector-surface standard's at-least-one-data-resource. The SDK `Connector`
and `run` entry serve one tool per method, the prompts, skills, ontology
resources, the source declaration and those data resources.

## Interfaces

Entry point `scion_sdk.connector`: `air-quality-mcp = "air_quality_mcp:connector"`.
Settings: `AIR_QUALITY_BASE_URL`, `OPENAQ_API_KEY`. Tools:
`air_quality_get_station_observations`, `air_quality_get_eea_bands`,
`air_quality_get_epa_breakpoints`. Resources: `reference://eea-bands`,
`reference://epa-breakpoints`. Source: none declared (R002).

## Reuse

Auth, TLS, delegation and retries: `scion_sdk.auth.client_factory`. Paging,
bounded sweeps and durable receipts: the SDK source lifecycle
(SCION-SOURCE-INGEST-R001). The AQI: computed engine-side from the EPA
breakpoints this connector serves (MEDULLA-GEOSPATIAL-R003). The reference
data: EEA (CC BY 4.0) and US EPA (public domain), bundled as JSON documents.

## Decisions

- Three read tools, not a dispatch surface: the observations read is one
  operation, and the two reference documents are served as their own reads
  beside it, no network.
- The reference facts are also data resources: `air_quality_mcp/tools.py`
  declares them with `@<server>.resource`, so the connector satisfies the
  connector-surface standard's at-least-one-data-resource without declaring an
  ingest stream (the geospatial resolver has no class for air quality, R002).
- The honest gap stays open: `SOURCES` is empty. The resolver
  (SCION-SOURCE-INGEST-R018) accepts only the geospatial-v1 classes; air
  quality has none, stays environment-v1 (MEDULLA-GEOSPATIAL-R001), and the
  connector neither re-declares nor re-points a domain class (R002/R003).
- No AQI computation here: the index is engine-side maths over the served
  EPA breakpoints (MEDULLA-GEOSPATIAL-R003); the connector serves facts.
- Full pages refuse rather than page: one catalog page and one latest page
  per station, mirroring the source project's acquisition limit; paging
  beyond one page belongs to the SDK source lifecycle.
- A free key is still a secret: the SDK auth declaration sends
  `OPENAQ_API_KEY` as the `X-API-Key` header; nothing credential-shaped in
  source or config.