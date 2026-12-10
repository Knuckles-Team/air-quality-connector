# Contract — Source-ingest class resolver

Provider: scion-sdk SCION-SOURCE-INGEST-R018
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R002
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R003

## Wire shape

The resolver `scion_sdk.geospatial.resolve_ontology_class` accepts only the twenty geospatial-v1 classes. A connector whose domain has no class declares no stream. This connector declares `SOURCES = ()`.

## Refusal codes

none. The connector never calls the resolver, because it declares no stream.

## Authoritative types

- `air_quality_connector/connector_sources.py::SOURCES` and `SCHEMA_VERSION`.

## Test vectors

- `tests/test_api_client.py::test_the_declared_sources_stay_empty`
