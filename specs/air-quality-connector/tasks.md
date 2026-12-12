# CONN-AIR-QUALITY-CONNECTOR — Tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R001 description`. Order is producer first.

- [x] T001 [US1] CONN-AIR-QUALITY-CONNECTOR-R001 One tool per operation, with the bounding-box guard and the acquisition-limit refusal.
- [x] T002 [US2] CONN-AIR-QUALITY-CONNECTOR-R002 The served reads carry no geospatial stream declaration; the honest gap, stated.
- [x] T003 [US2] CONN-AIR-QUALITY-CONNECTOR-R003 The ontology declares lifecycle bookkeeping only.
- [x] T004 [US3] CONN-AIR-QUALITY-CONNECTOR-R004 The ethics boundary: air quality, never people.
- [x] T005 [US1] CONN-AIR-QUALITY-CONNECTOR-R005 The key guards only the API read: the reference reads need no key; the observation read refuses OPENAQ_KEY_UNAVAILABLE without one.
- [x] T006 [US1] CONN-AIR-QUALITY-CONNECTOR-R006 Serve the scion-sdk 0.16 line: move the pin, relock, and bind the test.
- [ ] T007 [US1] CONN-AIR-QUALITY-CONNECTOR-R007 Execute the consolidation merge when the consolidation lane runs it: move the tools and classes to fire-and-air, RETIRE every row of this connector with pointers to the fire-and-air rows, re-point consumers in the same change, and add `tests/test_merge_retirement.py::test_connector_is_retired_with_pointers` (planned).
