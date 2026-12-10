# Contract — Connector surface standard

Provider: pipelines PIPE-GATES-R014
Consumer: air-quality-connector CONN-AIR-QUALITY-CONNECTOR-R001

## Wire shape

The connector surface standard requires a connector to account for its whole MCP surface: one tool per public API method, and at least one declared data resource for the served content. The air-quality connector serves one tool per `Api` method and declares the bundled reference documents as MCP data resources (`reference://eea-bands`, `reference://epa-breakpoints`), because it declares no ingest stream. The published audit reads the package only and imports nothing.

## Refusal codes

none. The standard binds the served surface shape, not a refusal; the read refusals belong to the tool contract.

## Authoritative types

- `air_quality_connector/tools.py::register_reference_tools` declares the data resources.
- `air_quality_connector/api_client.py::reference_document` reads the bundled documents.
- `air_quality_connector/__init__.py::connector` is the one declared connector.

## Test vectors

- `tests/test_api_client.py::test_the_reference_documents_are_served_as_data_resources`
- `tests/test_api_client.py::test_the_reference_reads_carry_their_documents`
