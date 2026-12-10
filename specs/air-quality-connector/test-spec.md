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

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-AIR-QUALITY-CONNECTOR-R001` | `CONN-AIR-QUALITY-CONNECTOR-R001` (a bad bbox raises a ValueError that the contract names `BAD_BBOX`; a non-integer station id is skipped) | n/a: the SDK client factory owns the missing key and base URL; the reference reads need no dependency | n/a: each read is stateless and holds no shared state | n/a: a full page refuses the whole read, so the read returns no partial result | n/a: every read is a side-effect-free GET, safe to repeat | `CONN-AIR-QUALITY-CONNECTOR-R001` (a full page of 1000 rows raises a ValueError that the contract names `ACQUISITION_LIMIT`; the connector sets no timeout of its own) | n/a: the surface is read-only; the SDK auth declaration sends the key | n/a: the connector stores nothing; the bundled documents ship with the package version |
| `CONN-AIR-QUALITY-CONNECTOR-R002` | n/a: the declaration takes no input | n/a: the declaration is static data | n/a: the declaration is immutable | n/a: the declaration has one state, empty | n/a: loading is a pure read | n/a: no I/O | n/a: the declaration holds no credential | `CONN-AIR-QUALITY-CONNECTOR-R002` (the empty source set stays until the geospatial vocabulary gains a class) |
| `CONN-AIR-QUALITY-CONNECTOR-R003` | n/a: the ontology takes no input | n/a: the ontology is a bundled file | n/a: the ontology is immutable | n/a: the file loads whole or not at all | n/a: serving is a pure read | n/a: no I/O beyond the bundled file | n/a: the ontology holds no credential | `CONN-AIR-QUALITY-CONNECTOR-R003` (the ontology declares no domain class, so a vocabulary move never changes stored data) |
| `CONN-AIR-QUALITY-CONNECTOR-R004` | n/a: the boundary takes no input | n/a: the boundary needs no dependency | n/a: the declarations are immutable | n/a: the declarations load whole | n/a: serving is a pure read | n/a: no I/O | `CONN-AIR-QUALITY-CONNECTOR-R004` (no served declaration names a person) | n/a: the boundary holds in every version |
