# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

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
  computed engine-side. Rows
  `CONN-AIR-QUALITY-CONNECTOR-R001`, `CONN-AIR-QUALITY-CONNECTOR-R004`.
- Honest empty source declaration: air-quality observations have no class in
  the medulla geospatial-v1 vocabulary, so the connector declares no ingest
  stream and states the seam. Rows `CONN-AIR-QUALITY-CONNECTOR-R002`,
  `CONN-AIR-QUALITY-CONNECTOR-R003`.
- Full pre-commit quality gate and flat `tests/` structure.

### Changed
- Hard-cutover rename: distribution `air-quality-mcp` →
  `air-quality-connector`, Python package `air_quality_mcp` →
  `air_quality_connector`, console script and connector entry point
  `air-quality-connector`, served tool names `air_quality_connector_get_*`,
  and spec prefix `CONN-AIR-QUALITY-CONNECTOR-`. No alias or shim carries
  the previous name.
