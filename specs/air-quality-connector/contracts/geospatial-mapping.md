# Contract — Geospatial vocabulary mapping

Provider: medulla MEDULLA-GEOSPATIAL-R001
Provider: medulla MEDULLA-GEOSPATIAL-R003
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R002
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R003
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R004

## Wire shape

The connector declares no ingest stream, so no record crosses this seam. The connector serves raw observations through its read tool. The engine owns the vocabulary, keeps the domain maths (the AQI computation) engine-side and computes it from the served EPA breakpoints; the connector never redeclares a domain class and computes nothing. No geospatial-v1 class names a natural person, and the connector declares none.

## Refusal codes

none. The connector declares no stream and so has nothing to refuse at this seam.

## Authoritative types

- `air_quality_connector/connector_sources.py::SOURCES` is the empty declaration.
- `air_quality_connector/ontology/air-quality.ttl` holds the sync-run class only.

## Test vectors

- `tests/test_api_client.py::test_the_declared_sources_stay_empty`
- `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping`
