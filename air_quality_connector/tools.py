"""The connector's own MCP registrations: the bundled reference documents.

The SDK derives one operation tool per :class:`~air_quality_connector.api_client.Api`
method. The EEA bands and the EPA AQI breakpoints are static reference data
bundled with the package; beside the observation tool, the connector declares
them as MCP data resources — the connector-surface standard's "at least one
declared data resource" (``PIPE-GATES-R014``), served here with
``@<server>.resource`` because this connector declares no ingest stream
(CONN-AIR-QUALITY-CONNECTOR-R002). They are reference facts only: the AQI itself is
computed engine-side from the EPA breakpoints (MEDULLA-GEOSPATIAL-R003), never
here.
"""

from __future__ import annotations

from typing import Any

from .api_client import reference_document


def register_reference_tools(mcp: Any) -> None:
    """Serve the bundled reference documents as MCP data resources."""

    @mcp.resource("reference://eea-bands")
    def eea_bands() -> dict[str, Any]:
        """The EEA European Air Quality Index hourly pollutant bands."""
        return reference_document("eea-bands.json")

    @mcp.resource("reference://epa-breakpoints")
    def epa_breakpoints() -> dict[str, Any]:
        """The US EPA AQI breakpoints (Table 6 and Equation 1)."""
        return reference_document("epa-breakpoints.json")
