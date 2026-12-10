# CONN-AIR-QUALITY-CONNECTOR — Research

Governing spec: [spec.md](spec.md). Plan: [plan.md](plan.md).

## Grounding

- Entry point: `pyproject.toml:21` binds the console script `air-quality-connector` to `scion_sdk.cli:serve`.
- Entry point: `pyproject.toml:25` binds the connector entry point to `air_quality_connector/__init__.py:8` (`connector`).
- Caller: the SDK serves each `Api` method of `air_quality_connector/api_client.py:109` as one tool.
- Caller: `air_quality_connector/auth.py:22` (`get_client`) hands the `Api` the SDK client factory from `air_quality_connector/auth.py:14`, unbuilt.
- Caller: `air_quality_connector/tools.py:21` (`register_reference_tools`) calls `reference_document` at `air_quality_connector/api_client.py:83`.
- Data store: none at runtime. `air_quality_connector/api_client.py:45` points at the bundled `air_quality_connector/reference/` documents.
- Data store: `air_quality_connector/ontology/air-quality.ttl:22` declares `AirQualitySyncRun`.
- Contract: `air_quality_connector/connector_contracts.py:31`, `:35` and `:39` declare the refusals `BAD_BBOX`, `ACQUISITION_LIMIT` and `OPENAQ_KEY_UNAVAILABLE`.
- Contract: `air_quality_connector/connector_contracts.py:69` declares the data location and `:78` the role.
- Contract: `air_quality_connector/connector_sources.py:21` declares `SOURCES = ()`.
- Dependency: `pyproject.toml:11` holds the scion-sdk requirement the connector installs.
- Exception: the bbox and acquisition-limit guards raise `RefusalError`, defined by the scion-sdk release the dependency list names (`pyproject.toml:11`); cross-repo row `SCION-CONNECTOR-CONTROL-R025.9` serves it as a stable code.
- Contract: `contracts/geospatial-mapping.md:1` and `contracts/source-ingest-resolver.md:1` name the two seams.
- Guard: `air_quality_connector/api_client.py:56` (`_bbox_box`), `:92` (`_require_openaq_key`) and `:38` (`PAGE_LIMIT`).
- Existing row: `CONN-AIR-QUALITY-CONNECTOR-R001`, `CONN-AIR-QUALITY-CONNECTOR-R002`, `CONN-AIR-QUALITY-CONNECTOR-R003`, `CONN-AIR-QUALITY-CONNECTOR-R004` and `CONN-AIR-QUALITY-CONNECTOR-R005`.
- Cross-repo row: `MEDULLA-GEOSPATIAL-R001` (vocabulary and ethics line) and `MEDULLA-GEOSPATIAL-R003` (engine-side AQI maths).
- Cross-repo row: `SCION-SOURCE-INGEST-R018` (class resolver) and `SCION-SOURCE-INGEST-R001` (source lifecycle).
- Cross-repo row: `PIPE-GATES-R014` (at least one declared data resource).

## Assumptions

- A-1: OpenAQ v3 needs an account key sent as `X-API-Key`. Status: resolved-by-fact `air_quality_connector/auth.py:16`. Decision: the SDK auth declaration sends `OPENAQ_API_KEY`, and only the observation read resolves it (D-6).
- A-2: One catalog page and one latest page per station fit the read. Status: decided D-1. Decision: a full page of 1000 rows refuses, and paging belongs to the SDK source lifecycle.
- A-3: Air quality has no geospatial-v1 class. Status: resolved-by-fact `air_quality_connector/connector_sources.py:1` and `tests/test_api_client.py::test_the_declared_sources_stay_empty`. Decision: declare no stream.
- A-4: The AQI is engine maths. Status: resolved-by-fact `air_quality_connector/api_client.py:18`. Decision: the connector serves the breakpoints and computes nothing.
- A-5: The bundled documents need no network. Status: resolved-by-fact `air_quality_connector/api_client.py:89`. Decision: the reference tools read package files.
- A-6: A station id that is not an integer may be hostile. Status: decided D-2. Decision: skip it, never interpolate it into a path.

## Gap sweep

- crud: n/a: the surface is read-only and has no create, update or delete path
- consumers: CONN-AIR-QUALITY-CONNECTOR-R001
- config: CONN-AIR-QUALITY-CONNECTOR-R001, CONN-AIR-QUALITY-CONNECTOR-R005
- docs: CONN-AIR-QUALITY-CONNECTOR-R001
- observability: n/a: the SDK serves traces and metrics for each tool call, and the connector adds none
- security-privacy: CONN-AIR-QUALITY-CONNECTOR-R004
- performance: CONN-AIR-QUALITY-CONNECTOR-R001
- deploy: n/a: the SDK serves the connector and the service repository path deploys it
- non-goals: CONN-AIR-QUALITY-CONNECTOR-R002

## Contradictions

- same-repo: none found against the rows of this repository
- cross-repo-index: none found; the index is absent locally, so the cited rows are checked by name only
- constitution: none found
- ecosystem-boundaries: none found; the engine owns the AQI and the SDK owns paging
- C-1: The service deploy note names `AIR_QUALITY_TOKEN`, while the code reads `OPENAQ_API_KEY`. Resolution: decided D-3; the service note carried the fix with the rename (`services/air-quality-connector/README.md` now names `OPENAQ_API_KEY`).
- C-2: Decision D-4 names a plain ValueError, while the bbox and acquisition-limit guards now raise the typed RefusalError. Resolution: decided D-7.

## Alternatives

- Force the observations onto a geospatial-v1 class. Rejected: no class fits, and a forced class misstates the data.
- Compute the AQI in the connector. Rejected: the engine owns domain maths and one computation avoids drift.
- Page through all stations in the read. Rejected: paging belongs to the SDK source lifecycle with durable receipts.
- Serve the reference documents only as tools. Rejected: the connector surface standard needs one declared data resource.
- Read the EEA and EPA sources at run time. Rejected: the reference facts change rarely, and a bundled copy needs no network.
- Build the governed client in `get_client` for every tool call. Rejected: the SDK resolves a declared credential when the client builds, so every tool would demand the key; the build belongs to the read that calls the API (D-6).

## Decisions

- D-1: A full page refuses, and paging belongs to the SDK source lifecycle.
- D-2: A station id that is not an integer is skipped and never enters a path.
- D-3: The code is the fact for the key name, and the service note needs its own fix.
- D-5: The resolver claim rests on the connector source docstring and the cross-repo row, and the cross-repo index checks it later.
- D-4: The connector keeps the contract codes as declared names and raises ValueError, because the SDK offers no code mapping.
- D-6: The key resolves lazily, inside the observation read: the SDK resolves a declared credential when the client builds, so `get_client` hands the unbuilt factory to `Api`, and the read refuses `OPENAQ_KEY_UNAVAILABLE` before it builds when no usable key resolves. The refusal message carries the code, so the served error names it; the message never carries the key or any part of it.
- D-7: scion-sdk 0.16 offers the typed-refusal exception `RefusalError`, so the bbox and acquisition-limit guards raise it with the declared codes; D-4's ValueError form is superseded for them.

## SDK refusal mapping

Fact: scion-sdk 0.16 defines `RefusalError(reason, message)` in `scion_sdk/exceptions.py` (SCION-CONNECTOR-CONTROL-R025.9). The bbox and acquisition-limit guards raise it with their declared codes. The served middleware stack puts `TypedRefusalErrorHandlingMiddleware` first (`scion_sdk/mcp/middleware.py`). That class serves an exception that names an integer `code` and a string `reason` as an MCP error carrying that code, the message `"<reason>: <message>"` and data `{"reason": <reason>}` (`scion_sdk/mcp/middleware.py:59-78`). A plain ValueError or TypeError still falls to the stock handler, which returns `-32602 Invalid params`; the bbox and acquisition-limit guards raise no plain refusal for their declared codes, and the observation read's key guard (R005) names `OPENAQ_KEY_UNAVAILABLE` in the ValueError message the served error carries (D-6). The SDK reads `Refusal(code=...)` entries to render the contract graph and to count declared refusals (`scion_sdk/surface_contracts/__init__.py:335-341`, `:565-570`). The caller sees the stable code, the message and the reason.

## Review

- Author: connector author agent
- Reviewer: independent reviewer agent
- R-1: The contract declares `BAD_BBOX` and `ACQUISITION_LIMIT`, yet the code raises a plain ValueError and the SDK never maps the codes. Closed by: decided D-4.
- R-2: The rows said the SDK client sets the request timeout, and no cited code shows it. Closed by: CONN-AIR-QUALITY-CONNECTOR-R001.
- R-3: Prose said calls refuse with the typed codes, which the served error does not carry. Closed by: CONN-AIR-QUALITY-CONNECTOR-R001.
- R-4: The contract text names `scion_sdk.geospatial.resolve_ontology_class`, which the installed SDK 0.15.1 does not contain. Closed by: decided D-5.
