# CONN-AIR-QUALITY-MCP — Air Quality connector

Owner: air-quality-mcp.

## Outcome

The air-quality connector serves the OpenAQ station-observations surface over
MCP: one read tool per public operation — the bounding-box station read and
the two bundled reference reads (the EEA European Air Quality Index bands and
the US EPA AQI breakpoints). It declares no ingest stream: air-quality
observations have no class in the medulla geospatial-v1 vocabulary, so the
honest seam is stated and left open (R002), the connector's own ontology
carries only its sync-lifecycle bookkeeping (R003), and no record names a
natural person as its subject (R004).

## Caller chain

A caller reads the station observations through the served tool
`air_quality_get_station_observations` (`air_quality_mcp/api_client.py`); the
SDK serves one tool per `Api` method — `air_quality_get_eea_bands` and
`air_quality_get_epa_breakpoints` read the bundled reference documents, no
network — plus the prompts, skills, ontology resources and the source
declaration through `connector://resources`. The same bundled reference
documents are declared as MCP data resources (`reference://eea-bands`,
`reference://epa-breakpoints`) by `air_quality_mcp/tools.py`, so the connector
accounts for its whole surface with at least one declared data resource even
though it declares no ingest stream (R002). Ingestion, bounded sweeps and
durable receipts are the SDK source lifecycle (SCION-SOURCE-INGEST-R001); the
AQI is computed engine-side from the EPA breakpoints
(MEDULLA-GEOSPATIAL-R003) — the connector holds no index computation and no
retention code of its own.

## Cross-repo seams

- Binds the medulla contract `specs/geospatial-world-model/contracts/connector-geospatial-mapping.md`
  (MEDULLA-GEOSPATIAL-R001 vocabulary, MEDULLA-GEOSPATIAL-R003 engine-side
  domain maths): the connector maps onto no geospatial-v1 class, never
  re-declares a domain class, and computes no AQI.
- Binds the scion-sdk contract `specs/scion-source-ingest/contracts/geospatial-live-feed.md`
  (SCION-SOURCE-INGEST-R018): the resolver accepts only the geospatial-v1
  classes, so a domain without one declares no stream rather than forcing
  one.

## Scope

In scope: the observation and reference operations, the (empty) source
declaration, the prompts, skills and ontology bookkeeping of the air-quality
surface.
Out of scope: server start, tests of SDK behavior, version files, container
rendering and gates (the SDK and pipelines own them); the geospatial and
environment vocabularies themselves (medulla); AQI computation and retention
(the engine).

## Why a new spec

No spec in this repository owns the air-quality operations, and no connector
spec owns the OpenAQ surface. The vocabularies this connector reads against
are owned by medulla (MEDULLA-GEOSPATIAL); the source-ingest family convention
is owned by scion-sdk (SCION-SOURCE-INGEST-R018). This spec owns this
connector's behavior against those contracts, including the honest gap it
leaves open.