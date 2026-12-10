# CONN-AIR-QUALITY-CONNECTOR — Implementation plan

Governing spec: [spec.md](spec.md). Rows: [requirements.md](requirements.md).

## Summary

`air_quality_connector/api_client.py` holds one method per OpenAQ operation: the station-observations read with the bounding-box form guard, the lazy key guard and the acquisition-limit RefusalError, and the two bundled reference reads. `air_quality_connector/auth.py` declares the client from SDK components (`ApiKey`; OpenAQ v3 needs the free private-account key as the `X-API-Key` header) and hands the unbuilt client factory to `Api`, so the key resolves inside the observation read that calls the API (R005). `air_quality_connector/connector_sources.py` declares no ingest stream. `air_quality_connector/tools.py` declares the bundled reference documents as MCP data resources with `@<server>.resource`. The SDK `Connector` and `run` entry serve one tool per method, the prompts, skills, ontology resources, the source declaration and those data resources.

## Technical Context

- **Language/Version**: Python 3.12 or newer (the repository standard).
- **Primary Dependencies**: `scion-sdk` (connector, auth, surface contracts) and `fastmcp` through the SDK.
- **Storage**: none at runtime; two bundled JSON reference documents under `air_quality_connector/reference/`.
- **Testing**: `pytest` with a mock HTTP client in `tests/test_api_client.py`; 60 s per-test timeout in `pytest.ini`.
- **Target Platform**: Linux console script over stdio, plus the published container image.
- **Project Type**: connector library with a console entry point.
- **Performance Goals**: one catalog read plus one latest read per station; the connector sets no timeout of its own.
- **Constraints**: read-only; one page of 1000 rows per read; no credential in source.
- **Scale/Scope**: three tools, two resources, zero ingest streams, one ontology class.

## Constitution Check

- R-I. One external system: pass. The connector wraps OpenAQ and its bundled reference facts only.
- R-II. One tool per API operation: pass. Each `Api` method is one tool; none dispatches by action.
- R-III. The SDK is the only dependency: pass. Auth, TLS, retries and paging come from SDK components.
- Organization limits: pass. The connector sets no numeric limit of its own.

## Project Structure

```text
air_quality_connector/
  __init__.py            existing: the Connector value
  api_client.py          existing: Api, _bbox_box, _require_openaq_key, reference_document
  auth.py                existing: SDK client factory, ApiKey, get_client
  connector_contracts.py existing: tool contracts, refusals, data locations
  connector_sources.py   existing: SOURCES = ()
  tools.py               existing: reference data resources
  ontology/air-quality.ttl  existing: sync bookkeeping ontology
  reference/             existing: eea-bands.json, epa-breakpoints.json
  prompts/ skills/       existing: served content
tests/test_api_client.py existing: all bound tests
```

## Phase 0: Research

Unknowns existed and are resolved in [research.md](research.md): the geospatial vocabulary gap, the key header and the page limit.

## Phase 1: Design

Written to [quickstart.md](quickstart.md) (the served proof path) and [contracts/](contracts/) (the two seams).

1. **Owner.** This repository owns every row. Medulla owns the vocabulary and the AQI maths; the SDK owns the resolver and the source lifecycle.
2. **Cohesion.** The bbox guard lives beside the read it protects. The reference documents and their resources live beside each other. Ontology and sources change for other reasons and stay apart.
3. **Dependency direction.** Package code imports the SDK and the standard library only. `tools.py` imports `api_client.py`, never the reverse.
4. **Interface depth.** The public surface is the three `Api` methods and `reference_document`. `reference_document` has two call sites: `air_quality_connector/api_client.py` and `air_quality_connector/tools.py`.
5. **Special cases.** A station id that is not an integer is skipped by one uniform type check. No branch patches one symptom.
6. **State.** none: the connector holds no lifecycle. The sync-run class in the ontology is bookkeeping the SDK owns.
7. **Environment.** The deployment varies `AIR_QUALITY_BASE_URL` and `OPENAQ_API_KEY`. `air_quality_connector/auth.py` is the one configuration reader: it declares the URL and the key scheme, and the observation read resolves the key through the SDK secret resolver inside the tool (R005).

Decisions:

- Three read tools, not a dispatch surface. The reference documents are their own reads, with no network.
- The reference facts are also data resources, so the connector meets the data-resource rule without an ingest stream.
- `SOURCES` stays empty. The resolver accepts only the geospatial-v1 classes, and air quality has none.
- The connector computes no AQI. The engine computes it from the served EPA breakpoints.
- A full page refuses rather than pages. Paging belongs to the SDK source lifecycle.
- The key is a secret. The SDK auth declaration sends `OPENAQ_API_KEY` as the `X-API-Key` header.
- The key resolves lazily, inside the observation read (R005): the SDK resolves a declared credential when the client builds, so the factory stays unbuilt until the read that calls the API runs. The reference reads build no client and need no key, and the read refuses `OPENAQ_KEY_UNAVAILABLE` before it builds when no usable key resolves.

## Phase 2: Task approach

Producer first: the tool surface (T001), then the source declaration (T002) and the ontology (T003), then the ethics boundary (T004), then the key posture of the reads (T005). Each task lands with its bound test.

## Complexity Tracking

none. The check passed.

## Build contract

Gates: `ruff`, `pytest -q` with the 60 s per-test timeout, and the pre-commit wave of `.pre-commit-config.yaml`. Code shapes: one `Api` method per operation, declarations as data, no copy of an SDK capability.

## Production caller chain

Console script `air-quality-connector` (`pyproject.toml:21`) starts `scion_sdk.cli:serve`. It loads `air_quality_connector/__init__.py::connector` through the entry point at `pyproject.toml:25`. The SDK `run` serves one tool per `Api` method from `air_quality_connector/api_client.py`. Each call takes the client through `air_quality_connector/auth.py::get_client`, which hands the SDK client factory to `Api` unbuilt; the station-observations read builds the client through the factory once its key guard passes. The resources come from `air_quality_connector/tools.py::register_reference_tools`.

## Cross-repo seams

- `MEDULLA-GEOSPATIAL-R001`, owned by medulla: the vocabulary seam. This repository's row is `CONN-AIR-QUALITY-CONNECTOR-R002`. See [contracts/geospatial-mapping.md](contracts/geospatial-mapping.md).
- `SCION-SOURCE-INGEST-R018`, owned by scion-sdk: the resolver seam. This repository's row is `CONN-AIR-QUALITY-CONNECTOR-R002`. See [contracts/source-ingest-resolver.md](contracts/source-ingest-resolver.md).
