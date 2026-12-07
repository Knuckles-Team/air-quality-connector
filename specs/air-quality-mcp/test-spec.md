# CONN-AIR-QUALITY-MCP — Test specification

| Test ID | Requirement | Proving test |
|---|---|---|
| T-001 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_station_observations_reads_its_endpoints` |
| T-002 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_a_station_without_an_integer_id_is_skipped` |
| T-003 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_a_bbox_outside_the_admitted_form_refuses` |
| T-004 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_a_full_page_refuses_the_read` |
| T-005 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_the_reference_reads_carry_their_documents` |
| T-006 | `CONN-AIR-QUALITY-MCP-R001` | `tests/test_api_client.py::test_the_reference_documents_are_served_as_data_resources` |
| T-007 | `CONN-AIR-QUALITY-MCP-R002` | `tests/test_api_client.py::test_the_declared_sources_stay_empty` |
| T-008 | `CONN-AIR-QUALITY-MCP-R003` | `tests/test_api_client.py::test_the_ontology_declares_only_sync_bookkeeping` |
| T-009 | `CONN-AIR-QUALITY-MCP-R004` | `tests/test_api_client.py::test_the_connector_never_tracks_a_person` |

SDK-generated behavior tests (fleet name, content, ontology, source, startup,
version) run from the SDK pytest plugin in any environment that installs it;
this repository copies none of them.
