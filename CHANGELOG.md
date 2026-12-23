# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-12-23

### Added
- Initial scaffold; release and delivery remain unclaimed.
- OpenAQ station-observations read (`air_quality_connector_get_station_observations`)
  over the v3 locations and latest reads, with the bbox form guard and the
  acquisition-limit refusal. Rows
  `CONN-AIR-QUALITY-CONNECTOR-R001`.
- Bundled US EPA AQI breakpoints and EEA European Air Quality Index bands as
  reference reads (`air_quality_connector_get_epa_breakpoints`,
  `air_quality_connector_get_eea_bands`) and MCP data resources
  (`reference://epa-breakpoints`, `reference://eea-bands`); the AQI itself is
  computed engine-side. Row `CONN-AIR-QUALITY-CONNECTOR-R001`.
- Honest empty source declaration: air-quality observations have no class in
  the medulla geospatial-v1 vocabulary, so the connector declares no ingest
  stream and states the seam. Rows `CONN-AIR-QUALITY-CONNECTOR-R002`,
  `CONN-AIR-QUALITY-CONNECTOR-R003`.
- Full pre-commit quality gate and flat `tests/` structure.
- The account key guards only the API read: the OpenAQ key resolves lazily
  inside the station-observations tool through the SDK secret resolver; with
  no usable key the read refuses the named code `OPENAQ_KEY_UNAVAILABLE`,
  builds no client and never leaks the key. The bundled reference reads and
  resources work keyless. Row `CONN-AIR-QUALITY-CONNECTOR-R005`.

### Changed
- Hard-cutover rename: distribution `air-quality-mcp` →
  `air-quality-connector`, Python package `air_quality_mcp` →
  `air_quality_connector`, console script and connector entry point
  `air-quality-connector`, served tool names `air_quality_connector_get_*`,
  and spec prefix `CONN-AIR-QUALITY-CONNECTOR-`. No alias or shim carries
  the previous name.

### Fixed
- The scaffold built the governed client for every tool call, so a server
  without `OPENAQ_API_KEY` failed even the bundled reads. The client now
  builds on the first network read: the keyless tools (the two bundled
  reference reads and their resources) serve without a key and only the
  station-observations read needs it.
