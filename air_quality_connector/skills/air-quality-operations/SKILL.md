---
name: air-quality-operations
skill_type: skill
domain: connector
description: >-
  Read OpenAQ station observations and the bundled EEA/EPA reference facts
  through the connector's MCP tools. Use when answering questions about
  station readings, pollutants, air-quality bands or AQI breakpoints.
---

# Air Quality operations

1. Read the station observations with `air_quality_connector_get_station_observations`,
   naming the bounding box (`west,south,east,north`).
2. Rate a reading only against the bundled reference facts:
   `air_quality_connector_get_eea_bands` for the EEA hourly pollutant bands and
   `air_quality_connector_get_epa_breakpoints` for the US EPA AQI breakpoints. Name the
   originating network and its licence with every station.
3. Never compute an AQI here: the index is the engine's, computed from the EPA
   breakpoints; the connector serves the readings and the reference facts.
   Never invent a reading the stations do not report.
4. The observations measure air, never people: no answer names a natural
   person as a subject of the data.
