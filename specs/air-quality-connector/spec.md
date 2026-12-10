# CONN-AIR-QUALITY-CONNECTOR — Air Quality connector

Owner: air-quality-connector.

## Outcome

The air-quality connector serves the OpenAQ station-observations surface over
MCP: one read tool per public operation — the bounding-box station read and
the two bundled reference reads (the EEA European Air Quality Index bands and
the US EPA AQI breakpoints). The OpenAQ account key guards the observation
read alone: the reference reads need no key (R005). It declares no ingest
stream: air-quality observations have no class in the medulla geospatial-v1
vocabulary, so the honest seam is stated and left open (R002), the
connector's own ontology carries only its sync-lifecycle bookkeeping (R003),
and no record names a natural person as its subject (R004).

## Caller chain

A caller reads the station observations through the served tool
`air_quality_connector_get_station_observations` (`air_quality_connector/api_client.py`); the
SDK serves one tool per `Api` method — `air_quality_connector_get_eea_bands` and
`air_quality_connector_get_epa_breakpoints` read the bundled reference documents, no
network — plus the prompts, skills, ontology resources and the source
declaration through `connector://resources`. The station read resolves the
account key inside the tool and refuses `OPENAQ_KEY_UNAVAILABLE` while no
usable key is configured; the reference reads build no client and need no key
(R005). The same bundled reference
documents are declared as MCP data resources (`reference://eea-bands`,
`reference://epa-breakpoints`) by `air_quality_connector/tools.py`, so the connector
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
  redeclares a domain class, and computes no AQI.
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

## User Scenarios & Testing

### User Story 1 - Read air quality for a map box (Priority: P1)

An analyst agent reads the latest station values for a map box. It uses the values and the bundled reference bands to explain air quality at a place.

**Given** a bbox of four ordered finite coordinates, **When** the agent calls `air_quality_connector_get_station_observations`, **Then** the result holds the bbox, its stations and each station's latest values.

**Given** a bbox outside the admitted form, **When** the agent calls the tool, **Then** the call raises a RefusalError that the contract names `BAD_BBOX`, and it sends no request.

**Given** a page of 1000 rows, **When** the tool reads it, **Then** the call raises a RefusalError that the contract names `ACQUISITION_LIMIT`.

**Given** no network, **When** the agent reads `air_quality_connector_get_eea_bands` or `air_quality_connector_get_epa_breakpoints`, **Then** the bundled document returns.

**Given** no `OPENAQ_API_KEY` configured, **When** the agent reads a reference tool, **Then** the bundled document returns and no client is built.

**Given** no usable `OPENAQ_API_KEY`, **When** the agent calls `air_quality_connector_get_station_observations`, **Then** the call raises a ValueError that names `OPENAQ_KEY_UNAVAILABLE`, builds no client and sends no request, and the refusal carries no part of the key.

### User Story 2 - Keep the vocabulary seams honest (Priority: P2)

A graph owner checks that the connector forces no stream onto a class that does not exist. The owner wants the gap stated and the ontology free of domain classes.

**Given** the source declaration, **When** the SDK loads it, **Then** it holds no ingest stream.

**Given** the connector ontology, **When** the SDK serves it, **Then** it declares only the sync-run class and its stream property.

### User Story 3 - Model air, never people (Priority: P2)

A privacy reviewer checks that the connector tracks no natural person.

**Given** the data locations, ontology, prompts and skill, **When** the reviewer reads them, **Then** none holds a person class and each states the never rule.

### Edge Cases

- A station id that is not an integer is skipped and never enters a request path.
- A bbox longer than 160 characters, or with an antimeridian crossing, raises the `BAD_BBOX` RefusalError.
- A station whose latest page holds 1000 rows raises the `ACQUISITION_LIMIT` RefusalError for the whole read.
- The OpenAQ key is missing, empty or unusable as a header: the observation read refuses the `OPENAQ_KEY_UNAVAILABLE` ValueError and sends no request; the reference reads need no key (R005).

## Requirements

- **FR-001**: The connector serves one tool per OpenAQ operation and the reference documents as data resources. Rows: CONN-AIR-QUALITY-CONNECTOR-R001.
- **FR-002**: The connector declares no ingest stream. Rows: CONN-AIR-QUALITY-CONNECTOR-R002.
- **FR-003**: The connector ontology declares sync bookkeeping only. Rows: CONN-AIR-QUALITY-CONNECTOR-R003.
- **FR-004**: The connector models air quality and never a person. Rows: CONN-AIR-QUALITY-CONNECTOR-R004.
- **FR-005**: The OpenAQ key guards only the API read: the reference reads need no key, and the observation read refuses without one. Rows: CONN-AIR-QUALITY-CONNECTOR-R005.

## Success Criteria

- **SC-001**: A valid bbox read returns every station of one page, and an invalid bbox sends zero requests. Rows: CONN-AIR-QUALITY-CONNECTOR-R001.
- **SC-002**: The declared source set holds 0 streams and the ontology holds 1 class. Rows: CONN-AIR-QUALITY-CONNECTOR-R002, CONN-AIR-QUALITY-CONNECTOR-R003.
- **SC-003**: Zero served declarations hold a person class. Rows: CONN-AIR-QUALITY-CONNECTOR-R004.
- **SC-004**: With no key configured, the reference reads succeed and the observation read refuses `OPENAQ_KEY_UNAVAILABLE` without sending a request. Rows: CONN-AIR-QUALITY-CONNECTOR-R005.

## Assumptions

- The OpenAQ v3 API serves the locations and latest reads named in R001, and it needs the account key.
- The SDK serves one tool per `Api` method and owns the client. The SDK also serves a RefusalError as an error carrying its stable code, and a plain ValueError as an invalid-params error without the contract code.
- The SDK resolves a declared credential when the client builds, so the connector defers the build into the observation read and refuses before it (R005).
- The engine computes the AQI from the served breakpoints; the connector never does.
