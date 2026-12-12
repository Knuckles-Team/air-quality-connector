# CONN-AIR-QUALITY-CONNECTOR — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_station_observations_reads_its_endpoints` |
| T-002 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_a_station_without_an_integer_id_is_skipped` |
| T-003 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_a_bbox_outside_the_admitted_form_refuses` |
| T-004 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_a_full_page_refuses_the_read` |
| T-005 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_the_reference_reads_carry_their_documents` |
| T-006 | `CONN-AIR-QUALITY-CONNECTOR-R001` | `tests/test_api_client.py::test_the_reference_documents_are_served_as_data_resources` |
| T-007 | `CONN-AIR-QUALITY-CONNECTOR-R002` | `tests/test_api_client.py::test_the_declared_sources_stay_empty` |
| T-008 | `CONN-AIR-QUALITY-CONNECTOR-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-009 | `CONN-AIR-QUALITY-CONNECTOR-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |
| T-010 | `CONN-AIR-QUALITY-CONNECTOR-R005` | `tests/test_api_client.py::test_the_reference_reads_need_no_key_and_build_no_client` |
| T-011 | `CONN-AIR-QUALITY-CONNECTOR-R005` | `tests/test_api_client.py::test_the_observation_read_refuses_without_a_key` |
| T-012 | `CONN-AIR-QUALITY-CONNECTOR-R005` | `tests/test_api_client.py::test_an_unusable_key_refuses_and_never_leaks_it` |
| T-013 | `CONN-AIR-QUALITY-CONNECTOR-R005` | `tests/test_api_client.py::test_the_observation_read_builds_the_client_only_with_a_key` |
| T-014 | `CONN-AIR-QUALITY-CONNECTOR-R006` | `tests/test_scion_0_16.py::test_the_scion_sdk_0_16_line_is_served` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-AIR-QUALITY-CONNECTOR-R001` | `CONN-AIR-QUALITY-CONNECTOR-R001` (a bad bbox raises a RefusalError that the contract names `BAD_BBOX`; a non-integer station id is skipped) | `CONN-AIR-QUALITY-CONNECTOR-R005` (the observation read refuses `OPENAQ_KEY_UNAVAILABLE` while the key is unusable; the SDK client factory owns the base URL; the reference reads need no dependency) | n/a: each read is stateless and holds no shared state | n/a: a full page refuses the whole read, so the read returns no partial result | n/a: every read is a side-effect-free GET, safe to repeat | `CONN-AIR-QUALITY-CONNECTOR-R001` (a full page of 1000 rows raises a RefusalError that the contract names `ACQUISITION_LIMIT`; the connector sets no timeout of its own) | n/a: the surface is read-only; the SDK auth declaration sends the key | n/a: the connector stores nothing; the bundled documents ship with the package version |
| `CONN-AIR-QUALITY-CONNECTOR-R002` | n/a: the declaration takes no input | n/a: the declaration is static data | n/a: the declaration is immutable | n/a: the declaration has one state, empty | n/a: loading is a pure read | n/a: no I/O | n/a: the declaration holds no credential | `CONN-AIR-QUALITY-CONNECTOR-R002` (the empty source set stays until the geospatial vocabulary gains a class) |
| `CONN-AIR-QUALITY-CONNECTOR-R003` | n/a: the ontology takes no input | n/a: the ontology is a bundled file | n/a: the ontology is immutable | n/a: the file loads whole or not at all | n/a: serving is a pure read | n/a: no I/O beyond the bundled file | n/a: the ontology holds no credential | `CONN-AIR-QUALITY-CONNECTOR-R003` (the ontology declares no domain class, so a vocabulary move never changes stored data) |
| `CONN-AIR-QUALITY-CONNECTOR-R004` | n/a: the boundary takes no input | n/a: the boundary needs no dependency | n/a: the declarations are immutable | n/a: the declarations load whole | n/a: serving is a pure read | n/a: no I/O | `CONN-AIR-QUALITY-CONNECTOR-R004` (no served declaration names a person) | n/a: the boundary holds in every version |
| `CONN-AIR-QUALITY-CONNECTOR-R005` | `CONN-AIR-QUALITY-CONNECTOR-R005` (an empty key or a key that cannot travel in a header refuses `OPENAQ_KEY_UNAVAILABLE`; the refusal never carries the key) | `CONN-AIR-QUALITY-CONNECTOR-R005` (the reference reads need no key and build no client; the observation read builds the client only once a usable key resolves) | n/a: the SDK client factory holds the one build lock | n/a: the refusal precedes any request, so the read returns no partial result | n/a: the check is a pure read of the secret reference | n/a: the connector sets no timeout of its own | `CONN-AIR-QUALITY-CONNECTOR-R005` (the key resolves server-side only; no tool parameter carries it) | n/a: the key name is the SDK auth declaration's; a rename moves declaration and check together |
| `CONN-AIR-QUALITY-CONNECTOR-R006` | n/a: the row reads a manifest and a lock, it takes no input | n/a: the dependency set is fixed by pyproject.toml | n/a: resolution is single-threaded at build time | n/a: the manifest and the lock resolve whole or not at all | n/a: reading them is a pure read | n/a: no I/O beyond the local files | n/a: the row holds no credential | `CONN-AIR-QUALITY-CONNECTOR-R006` (the bound test fails when a pin leaves the 0.16 line or the lock resolves another line) |
| `CONN-AIR-QUALITY-CONNECTOR-R007` | n/a: the merge change validates the fire-and-air build before any surface moves | n/a: the merge input is the consolidation decision and both connectors' committed surfaces; a missing source refuses the merge before any surface changes | n/a: the merge is a single build-time cutover; no runtime state | `CONN-AIR-QUALITY-CONNECTOR-R007` (a partially moved surface is never served; the cutover is all-or-nothing and the suite must stay green) | `CONN-AIR-QUALITY-CONNECTOR-R007` (the cutover is deterministic: same inputs, same moved surface) | n/a: no runtime limit; the merge budget is set by the builder, not the served surface | n/a: the tool surface is the boundary; upstream auth moves with the tools | `CONN-AIR-QUALITY-CONNECTOR-R007` (a superseding consolidation decision re-points the merge and re-proves the row) |

## Row test entries

- `CONN-AIR-QUALITY-CONNECTOR-R007`: `tests/test_merge_retirement.py::test_connector_is_retired_with_pointers` (planned; the merge change adds the test): after the merge change, every row of this connector is RETIRED with a pointer to a fire-and-air row, and no consumer references the retired surface.
